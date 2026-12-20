---
name: lin-publish
description: End-to-end workflow for preparing, publishing, and registering Lin packages on linlang-dev/packages and submitting or claiming entries in lin-community/awesome-lin. Use when creating a Lin library for publication, running lin publish, requesting package index registration, syncing packages as a maintainer, or opening a PR/issue on awesome-lin.
---

# Lin Package Publishing & Awesome-Lin Contribution Workflow

This skill covers the official workflow for publishing reusable Lin libraries to the static package index (`linlang-dev/packages`) and curating entries in the ecosystem directory (`lin-community/awesome-lin`).

## Overview

The Lin ecosystem separates **package distribution** from **ecosystem discovery**:

1. **`linlang-dev/packages`** — The official static sparse index (`lin-sparse-index-v1`) powering `lin search`, `lin info`, `lin add`, `lin fetch`, `lin update`, and `lin publish`. It is the source of truth for versions, commits, dependencies, and `[pure]` verification.
2. **`lin-community/awesome-lin`** — The curated directory organized by industry domain, showing both what exists today and what is still missing (`Wanted`).

**Order of operations for a reusable library:**
Prepare repo → Publish version tag (`lin publish`) → Register once on `linlang-dev/packages` (via Issue) → Submit entry PR to `lin-community/awesome-lin`.

---

## Phase 1: Prepare a Publishable Package

Use [`lin-community/lin-pkg-template`](https://github.com/lin-community/lin-pkg-template) as the starting template.

### Required Repository & Manifest Rules

- **Public GitHub repository** with `origin` pointing to `https://github.com/<owner>/<name>` (or SSH equivalent).
- **Root `lin.toml`** required at the repository root.
- **`name` must equal the lowercase repository name** and match `^[a-z0-9][a-z0-9_-]{0,63}$`. The package ID is `<owner>/<name>`.
- **All dependencies** (including target-specific dependencies) must be resolvable from the public index. Path dependencies cannot be published.
- **Commit `lin.lock`** (if present) and **ignore `.lin/`** in `.gitignore`.
- **Optional metadata fields** read by the index:
  - `description` (≤ 500 chars)
  - `description_zh` (≤ 500 chars)
  - `license` (≤ 120 chars, e.g. `"Apache-2.0"`)
  - `lin` (optional minimum/required Lin toolchain version, e.g. `">=0.18.0"`)

Example root `lin.toml`:

```toml
[package]
name = "my_pkg"
version = "0.1.0"
entry = "src"
lin = ">=0.18.0"
description = "Concise one-sentence English description."
description_zh = "简明的一句话中文描述。"
license = "Apache-2.0"

[dependencies]
```

### Automatic `[pure]` Verification

Do **not** manually add a `pure` field to `lin.toml`. The `linlang-dev/packages` indexer automatically verifies and sets `"pure": true` (enabling `lin search --pure` and the `[pure]` badge) when **both** conditions hold:

1. Non-test `.lin` files under `entry` (default `src`) exist and contain no `import std.ffi`, `@Extern`, or `@Link`.
2. Every transitive dependency resolves to a `pure` version in the index.

### Quality & CI Checks

Before publishing, ensure the repository has a clear `README.md`, a `LICENSE` file, and passes all checks locally:

```sh
lin fmt --check
lin check --deny-warnings
lin test
```

In GitHub Actions CI, install Lin via the official installer (`install.sh` / `install.ps1`) and add `$HOME/.lin/bin` to `GITHUB_PATH`. On **Lin 0.17.1+ / 0.18.0**, do **not** manually export `LIN_HOME`—the toolchain resolves its own home automatically.

---

## Phase 2: Publish & Register on `linlang-dev/packages`

### Step 1: Dry Run

From a **clean** Git working tree on the commit you intend to release:

```sh
lin publish --dry-run
```

This validates `lin.toml`, Git state, and tags, and runs type-checking and tests without creating or pushing tags. If `lin.lock` changes during validation, commit it before proceeding.

### Step 2: Push the Version Tag

```sh
lin publish
```

This repeats validation and pushes an **unprefixed SemVer tag** matching `package.version` (for example `0.1.0`, **NOT** `v0.1.0`).

> **Critical tag rules:**
> - Tags must be unprefixed SemVer (`0.1.0`, `1.2.3`, `0.2.0-rc.1`). Prefixed tags like `v0.1.0` are ignored by the index.
> - **Never move or delete a published tag.** Rewriting or deleting an indexed tag triggers the tamper-protection freeze for the package. Always ship fixes as a new version (e.g. `0.1.1`).

### Step 3: Request Registration (Once per Repository)

Each repository only needs to be registered **once**:

1. Open an Issue on `linlang-dev/packages`:
   - Title: `Register <owner>/<name>`
   - Body: `https://github.com/<owner>/<name>`
   - URL template: `https://github.com/linlang-dev/packages/issues/new?title=Register%20owner%2Fname&body=https%3A%2F%2Fgithub.com%2Fowner%2Fname`
2. Wait for a maintainer to review ownership and run the registration workflow.
3. **Never open a PR directly editing `.github/registry.json`, `index.json`, or `<owner>/<name>` files.** The `Validate Index` CI workflow explicitly rejects PRs that modify generated data or the allowlist.
4. For all **future releases** of an already-registered repository, simply run `lin publish` (or push the new SemVer tag). The scheduled `Sync packages` workflow scans registered repositories every 15 minutes and indexes new tags automatically.

### Maintainer Reference (`linlang-dev/packages`)

For maintainers reviewing a registration issue:

1. Verify repository ownership, public visibility, root `lin.toml`, license, and valid unprefixed SemVer tag.
2. Trigger the `Sync packages` workflow on `main` (runs serially via the `packages-sync` concurrency group so concurrent registrations do not cancel each other):
   ```sh
   gh workflow run sync.yml -R linlang-dev/packages -f register=<owner>/<name>
   ```
3. For local read-only verification (requires Python 3.11+ and authenticated `gh`):
   ```sh
   python3 -B -m unittest discover -s .github -p 'test_*.py'
   python3 -B .github/index.py verify
   python3 -B .github/index.py sync --dry-run
   ```

---

## Phase 3: Submit or Claim on `lin-community/awesome-lin`

### Adding a New Entry (PR)

1. **Publish first:** If the project is a reusable Lin library, it must already be registered on `linlang-dev/packages` before adding it to `awesome-lin`.
2. **Keep entries concise:** Never include version numbers or download counts (those live in `packages`). Use this exact format:
   ```markdown
   - [owner/name](https://github.com/owner/name) `(pkg)` — One-sentence description. `lin add owner/name`
   ```
   Scope tags:
   - `(std)` — Built-in standard library
   - `(pkg)` — Pure-Lin third-party package on `packages`
   - `(ffi)` or `(pkg, ffi)` — C/native FFI binding package
   - `(gen)` — Source Generator plugin (`std.gen`)
   - `(tool)` — Editor plugin or standalone CLI tool
3. **FFI vs. Pure-Lin rule (Important):**
   - When an **FFI binding** is published, add it under `Available` marked with `(ffi)`.
   - **Keep the corresponding Pure-Lin target in the `Wanted` table** (do not delete it). Lin prioritizes zero-libc single-binary static distribution and cross-platform portability, so pure-Lin implementations remain wanted even after an FFI wrapper exists.
4. **Update both languages:** Edit `README.md` and keep `README.zh-CN.md` in sync. Update the top **Are We Ready Yet?** summary table if the domain's capabilities or maturity changed.
5. **Link closed issues:** If the entry fulfills a **Wanted** item (including pure-Lin requirement), move it out of the `Wanted` table and include `Closes #<issue>` in the PR description.

### Claiming or Requesting a Wanted Item

- Open an issue using the **Wanted Package / Tool** template with clear **MVP scope** (what `0.1.0` should do and what is out of scope) and any compiler/`std` blockers.
- To claim an open Wanted issue, comment with your repository link. Claims with no visible code or updates for **14 days** may be reopened for other contributors.
- **Boundary rule:** Formats, protocol clients, database drivers, web routers, CLI helpers, and FFI/engine bindings belong in third-party packages (`packages`); compiler, runtime, and `std`/`core` additions belong in `linlang-dev/lin`.

---

## Common Pitfalls Checklist

- [ ] **Using `v0.1.0` instead of `0.1.0`:** Index requires unprefixed SemVer tags (`0.1.0`).
- [ ] **Opening a PR on `linlang-dev/packages` to register a package:** Registration is Issue-only (`Register owner/name`); PRs editing `.github/registry.json` or `index.json` fail CI.
- [ ] **Moving or force-pushing an existing tag:** Freezes automatic indexing for the package; always cut a new patch version instead.
- [ ] **Mismatch between `lin.toml` `name` and repo name:** `package.name` must match the lowercase GitHub repository name.
- [ ] **Deleting a Pure-Lin `Wanted` row after publishing an FFI wrapper:** Keep the Pure-Lin item in `Wanted` and list the FFI package under `Available` with `(ffi)`.
- [ ] **Putting version numbers in `awesome-lin` entries:** Omit version numbers; `packages` is the single source of truth.
- [ ] **Forgetting `README.zh-CN.md`:** Keep English and Chinese READMEs synchronized in `awesome-lin`.
- [ ] **Manually setting `LIN_HOME` in CI:** Unnecessary on `lin 0.17.1+` / `0.18.0`.
