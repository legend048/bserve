# bserve — Repository Instructions

## Language & Toolchain
- Written in **Blood Lang** (`v0.0.27`), pinned in `package.blood` (`toolchain: "0.0.27"`).
- Official dependencies: `html`, `http`, `watch` (locked in `package.lock`).
- Line endings: **LF (`\n`)** everywhere.
- Never use `;` statement terminators or `/* */` comments (`//` and `///` only).
- Never invent APIs: inspect with `blood show --sig <sym>` and `blood map --sig '<glob>'`.

## Commands
- Typecheck & ownership: `blood check --all-errors`
- Lint: `blood lint`
- Test: `blood test --engine native --all-reaching`
- Release build: `blood build bserve.main --release -o target/bserve`
- Package lock/fetch: `blood pkg lock && blood pkg fetch`

On WSL2 with user-space toolchain:
```sh
export PATH="$HOME/.blood/bin:$HOME/.local/clang-18/bin:$PATH"
export BLOOD_DB="$HOME/.cache/blood-bserve-db"
export BLOOD_CC="$HOME/.local/clang-18/bin/clang"
```

## Architecture
- `src/errors.blood` — typed CLI errors and exit codes (`0`, `1`, `2`).
- `src/config.blood` — `Config`, `VERSION`, IPv4 parser, loopback check.
- `src/cli.blood` — pure CLI flag parser, help text, version string.
- `src/mime.blood` — MIME detection, charset decoration, SPA asset extension check.
- `src/paths.blood` — URL decoding, normalization, traversal & sensitive-file blocking, containment checks.
- `src/reload.blood` — `/__bserve/events` SSE constants and HTML live-reload script injection.
- `src/watcher.blood` — wrapper around official `watch.Watch` with ignore list and `80ms` coalescing.
- `src/listing.blood` — zero-dependency responsive HTML directory listing with strict escaping.
- `src/static.blood` — request router, static file handler, `64 KiB` chunked streaming, SPA fallback, custom 404.
- `src/logger.blood` — colored terminal banner, request logger, reload notifications, `NO_COLOR`/TTY handling.
- `src/server.blood` — `http.Exchange`, `run_watch_worker`, `prepare_server`, `--open`.
- `src/main.blood` — CLI entrypoint providing `std.sys.Host`, `std.os.Libc`, `std.tasks.PoolTasks`, `http.SseHub`, and `BserveExchange`.

## Safety Notes
- Handlers must never trap on untrusted request input (avoid unchecked integer overflow or out-of-bounds indexing).
- Always validate resolved paths with `is_resolved_path_safe` before reading or listing.
- Do not modify files on disk during HTML live-reload injection.
