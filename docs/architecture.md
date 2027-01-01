# Architecture

`bserve` is structured as a single Blood package (`package.blood`) with focused modules under `src/`, built on top of Blood's official `http`, `watch`, and `html` packages.

## Request Flow

```text
TCP Listener (http.BoundServer)
        │
        ▼
  BserveExchange (http.Exchange)
        │
        ├── GET/HEAD /__bserve/events (--watch)
        │       └── Subscribe to http.SseHub topic "bserve-reload"
        │           Return http.Outcome.Sse
        │
        ├── Path validation & decoding (src/paths.blood)
        │       ├── Bad syntax / NUL / control / raw backslash  -> 400
        │       └── Traversal / dotfile / sensitive key         -> 404
        │
        ├── Filesystem resolution (std.sys.Fs.resolve + is_resolved_path_safe)
        │       ├── Regular file
        │       │     ├── --watch + HTML -> in-memory script injection (src/reload.blood)
        │       │     ├── > 1 MiB (no Range) -> 64 KiB chunked http.Outcome.Pull
        │       │     └── <= 1 MiB or Range -> http.open_static_file (ETag, 304, 206, 416)
        │       └── Directory
        │             ├── Missing trailing slash -> 308 redirect
        │             ├── index.html exists -> serve index.html
        │             └── --list enabled -> render escaped HTML browser (src/listing.blood)
        │
        ├── SPA fallback (--spa)
        │       └── Non-asset path accepting HTML -> serve root index.html (200)
        │
        └── Not found -> custom 404.html or built-in HTML 404
```

## Live Reload Flow

1. When `--watch` is passed, `src/watcher.blood` opens Blood's official `watch.Watch` backend (`inotify` + `epoll` on Linux, `FSEvents` on macOS, `ReadDirectoryChangesW` on Windows).
2. `watch.Config` ignores VCS, dependency, and editor temp directories (`.git`, `.hg`, `.svn`, `node_modules`, `.venv`, `venv`, `__pycache__`, `.DS_Store`, `target`, `*.swp`, `*.swo`, `*.tmp`, `*~`) and coalesces rapid events over an `80ms` window.
3. A scoped `std.tasks` worker (`run_watch_worker` in `src/server.blood`) blocks up to `80ms` on `watch.Watch.next_batch`, filters out blocked/sensitive relative paths, logs each changed file, and publishes a `reload` event to the shareable `http.SseHub` (waking the HTTP reactor immediately with zero idle polling timer).
4. Connected browsers listening on `/__bserve/events` via `EventSource` reload automatically and reconnect seamlessly on transient disconnects.

## Module Responsibilities

| File | Responsibility |
|---|---|
| `src/errors.blood` | Typed CLI errors and exit codes (`0`, `1`, `2`) |
| `src/config.blood` | `Config`, `VERSION`, IPv4 parser, loopback check |
| `src/cli.blood` | Pure CLI parser, help text, version string |
| `src/mime.blood` | MIME lookup, UTF-8 charset decoration, SPA asset extension check |
| `src/paths.blood` | URL decoding, traversal/dotfile/sensitive-file blocking, containment |
| `src/reload.blood` | SSE endpoint constants and HTML `<script>` injection |
| `src/watcher.blood` | Official `watch.Watch` wrapper with ignore rules & debouncing |
| `src/listing.blood` | Zero-dependency responsive HTML directory browser |
| `src/static.blood` | Request routing, static files, `64 KiB` streaming, SPA fallback, 404 |
| `src/logger.blood` | ANSI color detection, startup banner, request/reload logging |
| `src/server.blood` | `BserveExchange`, `WatchTicker`, `http.BoundServer`, signals, `--open` |
| `src/main.blood` | Entry point providing `std.sys.Host` and `std.os.Libc` |
