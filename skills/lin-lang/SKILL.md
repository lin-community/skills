---
name: lin-lang
description: Practical guide for writing, testing, and debugging Lin (0.19.3+) code, with syntax/pitfall cheat sheets and a live local API lookup workflow for std, core, and third-party packages. Use when writing .lin programs or libraries, fixing Lin compiler errors (SEM/SYN/IR/PKG), checking APIs, or running lin check/test/fmt/doc/inspect.
---

# Lin Programming Language AI Quick-Start & Live Lookup (0.19.3+)

Use this skill whenever writing, editing, or debugging `.lin` code. **Never guess standard library or package APIs from Go, Rust, or Swift**—follow the cheat sheet below and use the 4-step live lookup workflow in Section 4 to read exact signatures directly from the installed toolchain and `.lin/deps/`.

---

## 1. Core Mental Model & Verified Example

Lin is statically typed and declarative: **value types by default** (`struct`, `enum`, `Array[T, N]`), **GC-managed references** (`^T`, created with `box expr`), and **explicit unions** (`T ! E` = `Result[T, E]`, `?T` = `Option[T]`).

```lin
import std.strings

pub struct Counter {
	pub name: String
	count: I64 = 0
}

def Counter {
	pub fun New(name: String) -> Counter {
		Counter{ name: name; count: 0 }
	}

	// Value receiver (read-only copy)
	pub fun Value(self) -> I64 { self.count }

	// Mutable receiver: must declare `var self`
	pub fun Inc(var self, delta: I64) {
		self.count += delta
	}
}

pub enum ParseErr {
	Empty
	BadNumber(String)
}

pub fun ParsePositive(s: String) -> I64 ! ParseErr {
	if s.Len() == 0 {
		return .Err(.Empty)
	}
	let n = match I64.Parse(s) {
		.Some(v) => v
		.None => return .Err(.BadNumber(s))
	}
	if n <= 0 {
		return .Err(.BadNumber(s))
	}
	.Ok(n)
}

fun main() {
	var c = Counter.New("hits")
	c.Inc(3)
	Println(c.name + "=" + c.Value().ToString())
}
```

### Syntax Rules AI Models Frequently Miss

| Topic | Correct Lin Syntax | Common Wrong Guess |
| :--- | :--- | :--- |
| Printing | `Println("hi")` / `Print("hi")` (in prelude) | `println(...)`, `fmt.Println(...)`, `io.Println(...)` |
| Methods | `def MyType { pub fun Foo(var self) ... }` | `impl MyType`, `func (m *MyType)` |
| Trait impl | `def MyType: io.Reader { ... }` | `impl io.Reader for MyType` |
| Generic bounds | `fun F[T](x: T) where T: Eq & Hash` (`where` forbidden on `struct`/`enum`) | `fun F[T: Eq](x: T)` |
| Struct literals | `Point{ x: 1; y: 2 }` (`;` or newline separates fields) | `Point{ x: 1, y: 2 }` (comma fails) |
| Enum variants | `.Ok(v)`, `.Err(e)`, `.Some(v)`, `.None`, `.Variant` | `Ok(v)`, `None` without leading `.` |
| Error propagation | `let v = try Foo()` (unwraps `T ! E` or returns `.Err`) | `Foo()?` |
| Discard non-Unit | `_ = expr` (required by `SEM071`) | `let _ = expr` (forbidden: `SEM070`) |
| Slicing | `xs[0..2]` returns read-only `Slice[T]` | `xs.Slice(0, 2)` on `List[T]` |
| Loops | `for cond { ... }`, `for x in xs { ... }`, `for i in 0..n { ... }` | `while cond { ... }` (`while` is not a keyword) |
| Primitives `ToString`/`Parse` | `import std.strings`: `n.ToString()`, `I64.Parse(s)`, `U64.Parse(s)`, `F64.Parse(s)` | `n.ToString()` without `std.strings`, or `s.ParseI64()` |
| Re-exports | Not supported (`pub import` does not exist) | `pub import foo` |
| Visibility | `pub` (public), `internal` (package-wide), default (module-private) | `pub(crate)`, `private` |
| `Unit` value | `{}` (e.g., `return .Ok({})`) | `()` |

---

## 2. High-Frequency Prelude & `std` Quick Reference (0.19.3)

Built into `std.prelude` (no `import` needed):
- **Output / Panic**: `Print(s)`, `Println(s)`, `Assert(cond, msg)`, `I64ToString(n)`, `panic(msg)`.
- **`List[T]`**: `New()`, `WithCapacity(cap)` *(0.19.3)*, `Reserve(additional)` *(0.19.3)*, `AppendSlice(Slice[T])` *(0.19.3)*, `AppendAll(List[T])` *(0.19.3)*, `Push(v)`, `Pop()`, `Len()`, `Clear()`, `Get(i) -> ?T`, `Set(i, v)`, `Swap(i, j)`, `Sort()`, `Seq()`, `SubMut(from, to)`.
- **`Map[K, V]`**: `New()`, `Set(k, v)`, `Get(k) -> ?V`, `GetOr(k, fallback)`, `Has(k)`, `Delete(k)`, `Len()`, `Keys()`, `Values()`.
- **`Set[T]`**: `New()`, `Add(v)`, `Has(v)`, `Delete(v)`, `Len()`.
- **`StringBuilder`**: `New()`, `Append(String)`, `AppendI64`/`AppendU64`/`AppendF64`/`AppendBool`/`AppendByte`/`AppendChar`, `Len()`, `Build()`.
- **Concurrency**: `spawn fun() { ... } -> Task[T]`, `Task.Join()`, `Channel[T].New(cap)`, `TrySend`, `TryRecv`, `RecvTimeoutMs(ms)`, `Close()`, `Mutex[T].New(init)`.

Common `std` traps to remember:
- **`std.testing`**: Line 1 `@file:When(BuildTarget.IS_TEST)`; `@Test fun TestX(t: ^testing.Test)`. Methods: `t.Assert(cond, msg...)`, **`t.Equal(actual, expected, msg...)`** *(NOT `AssertEq`)*, `t.NotEqual`, `t.Error`, `t.Fail`, `t.Skip`.
- **`std.fs`**: `ReadText`, `WriteText`, `WriteBytes`, `File.Open`/`Create` (`io.Reader`/`io.Writer`/`Close`), `Exists`, `Stat`, `EnsureDir`, `Remove`, `RemoveAll`. **No `fs.ReadBytes(path)`**—read binary files via `File.Open` + bounded `Read` loop.
- **`std.os`**: `Args()`, `Env(name)`, `LookupEnv(name) -> ?String`, `SetEnv`, `UnsetEnv`, `Cwd`, `Exit`. **No `os.Environ()`** to enumerate all environment variables.
- **`std.net`**: `TcpStream.Connect` / `ConnectTimeoutMs`, `SetReadTimeoutMs`/`SetWriteTimeoutMs`, `SetNoDelay(Bool)` *(0.19.3)*, `Send(String)`, `SendAll(String)` *(0.19.3)*, `Recv(max)`, `Read`/`Write` (`std.io`), `Close()`; `TcpListener`, `UdpSocket`.
- **`std.json`**: `JsonValue.Parse(src) -> ^JsonValue` is **lenient (no error return)**; `Stringify()` escapes control chars per RFC 8259 *(0.19.3)*.
- **`std.time`**: Use **`time.SystemTime.Now()`** for wall-clock Unix timestamps (NOT monotonic `Instant.Now()` / `NowNanos()`).

---

## 3. CLI Toolchain & Verification Gates

```sh
lin fmt -w .                   # Format in-place
lin fmt --check .              # Verify formatting (CI gate)
lin check --deny-warnings .    # Type-check with warnings as errors
lin test --no-cache .          # Run tests (disable cache)
lin test --no-cache --race .   # Run tests with data-race detector
lin check --error-format json  # Structured NDJSON diagnostics
```

### Multi-Submodule Package Gotcha (`src/<submod>/`)

If a package has `.lin` files directly inside `src/` **and** submodules in `src/<mod>/`, `lin test --no-cache .` only scans top-level `src/` and prints `ok pkg (0 tests found)`.
- **Never treat `(0 tests found)` as passing.**
- Check and test each submodule explicitly: `lin check --deny-warnings src/<mod>` and `lin test --no-cache src/<mod>`.

---

## 4. Universal 4-Step Live API Lookup (No Stale Copies Needed)

Do **not** rely on memory or copied docs for `std`, `core`, or third-party packages. The official Lin installer already places `std/`, `core/`, and `docs/` under `$HOME/.lin/toolchains/<ver>/` (or `$LIN_HOME`), and `lin fetch` places every dependency under `.lin/deps/<pkg>/`.

1. **Discover packages**:
   ```sh
   lin search <query>             # Add --pure for pure-Lin packages only
   lin info <owner/name>          # Check versions and dependencies
   ```
2. **Read a dependency's own entry doc first**:
   - Check `.lin/deps/<pkg>/llms.txt` (if present—compact AI cheat sheet), then `.lin/deps/<pkg>/README.md`.
3. **Inspect exact signatures on demand** (always matches the installed compiler & `lin.lock`):
   ```sh
   lin doc <dir> --format md -o /tmp/lin_doc   # Generate Markdown API docs (e.g., $HOME/.lin/toolchains/<ver>/std/net or .lin/deps/<pkg>/src)
   lin inspect <file-or-dir> --format json     # Machine-readable semantic JSON
   lin targets                                 # Built-in target list and capabilities
   ```
   *(Tip: for multi-submodule packages where `src/` contains top-level `.lin` files, pass `src/<mod>` to `lin doc`.)*
4. **Consult the language spec locally when unsure of grammar**:
   - Read `$HOME/.lin/toolchains/<ver>/docs/spec.en.md` (or `spec.md`) for authoritative syntax and typing rules.

---

## 5. Practical Pitfalls (`lin 0.19.3`)

- **Value structs copy on assignment/call**: Share mutable state via `^T` (`box`) or `var self` methods.
- **Closures cannot mutate captured outer `var`** (`SEM016` / `SEM074`): Capture a `let` copy, or store mutable state in `^T` / a `List`.
- **`defer` captures value-struct snapshots**: Close value-type handles (`file.Close()`, `stream.Close()`) explicitly on every return path, or box in `^T`.
- **Avoid `const` mutable `List`**: Each reference rematerializes a fresh list; use a helper function or fixed `Array[T, N]` for lookup tables.
- **`core.sync.OnceFlag` is spin-only**: Never use it to block cooperative coroutines; use `std.sync.Once` or `Channel`.
- **`--race` and hand-rolled `core.atomic` spinlocks**: Prefer `Channel[Bool]` semaphores for mutual exclusion so `--race` stays clean.
- **Avoid `O(N^2)` buffer/string growth**: Use `StringBuilder` for text and `List[U8].WithCapacity`/`AppendSlice` for binary buffers.
- **Target gates**: Gate network/thread/fs/test files with `@file:When(BuildTarget.HAS_NET)` / `HAS_THREADS` / `HAS_FS` / `IS_TEST`.
- **Pure-Lin packages**: Keep `std.ffi`, `@Extern`, and `@Link` out of non-test source files so the package index auto-tags it `[pure]`.
