# bserve

> A lightweight development server, built in Blood.

`bserve` is a fast, minimal, standalone static HTTP/1.1 development server written natively in [Blood Lang](https://blood-lang.org/) (`v0.0.27`). It uses Blood's official `http`, `watch`, and `html` packages with zero runtime dependencies outside standard OS libraries.

## Status

- **Current version:** `v0.1.0` (early release, built on pre-1.0 Blood `v0.0.27`)
- **Verified target:** Linux `x86_64` (built, tested, and benchmarked locally)
- **CI-configured targets:** Linux `x86_64`, Linux `arm64`, macOS `arm64` (unverified until run in GitHub Actions)
- **Windows:** Experimental; see [docs/windows.md](docs/windows.md) for required LLVM and MSVC Build Tools

`bserve` is a **local development server**. It is not intended or audited for production internet traffic.

## Features

- Static HTTP/1.1 serving for HTML, CSS, JavaScript, JSON, SVG, images, fonts, WASM, media, and binary files.
- `GET` and `HEAD` support with accurate `Content-Type` (including UTF-8 charset decoration), `Content-Length`, `ETag`, `Last-Modified`, conditional `304 Not Modified`, single byte ranges (`206`), automatic `index.html` resolution, trailing-slash redirects (`308`), custom `404.html`, empty files, URL-encoded filenames, and `64 KiB` chunked streaming for files larger than `1 MiB`.
- Live reload (`--watch`) powered by Blood's official `watch` package and Server-Sent Events (`/__bserve/events`) with `80ms` event coalescing, ignore rules (`.git`, `node_modules`, editor swap files), automatic client reconnection, and in-memory HTML `<script>` injection that never modifies files on disk.
- Responsive, zero-dependency HTML directory browser (`--list`) with light/dark mode, parent navigation, human-readable file sizes, modification dates, URL-encoded links, and HTML escaping.
- Single-page application fallback (`--spa`) serving `index.html` for navigation routes while returning `404` for missing static assets.
- Colored terminal startup banner, per-request logs with measured durations, reload notifications, `NO_COLOR`/`TERM=dumb`/TTY detection, and non-loopback bind warning.
- Security defaults: loopback binding (`127.0.0.1`), path traversal blocking, URL decoding & control/NUL/backslash rejection, symlink containment checks, dotfile & private key blocking, Windows reserved name guards, and `X-Content-Type-Options: nosniff`.
- Graceful shutdown on `SIGINT` and `SIGTERM`.

## Installation

### Build from source (recommended for `v0.1.0`)

Requires [Blood `v0.0.27`](https://github.com/anomalyco/blood/releases/tag/v0.0.27), Clang 16+, and LLD.

```sh
blood pkg fetch
blood check --all-errors
blood lint
blood test --engine native --all-reaching
blood build bserve.main --release -o target/bserve
```

### Release install scripts

Templates for SHA-256 verified release downloads are provided in `scripts/install.sh` and `scripts/install.ps1`. Once GitHub releases are published under your repository, set `BSERVE_REPO=<owner>/<repo>` to install.

## Quick Start

```sh
./target/bserve ./examples/basic-site
```

Open `http://127.0.0.1:8080` in your browser. Press `Ctrl+C` to stop.

## CLI Reference

```text
bserve [DIR] [OPTIONS]
```

| Flag | Description | Default |
|---|---|---|
| `[DIR]` | Directory to serve | `.` |
| `-p, --port <PORT>` | Server port (`0..=65535`) | `8080` |
| `-H, --host <HOST>` | Bind address (`localhost` or IPv4) | `127.0.0.1` |
| `-w, --watch` | Enable live reload via Server-Sent Events | `false` |
| `-o, --open` | Open default browser on startup | `false` |
| `--spa` | Enable SPA fallback to `index.html` | `false` |
| `--list` | Enable HTML directory listing | `false` |
| `-q, --quiet` | Disable request logs | `false` |
| `--no-color` | Disable ANSI terminal colors | `false` |
| `-h, --help` | Display help message | |
| `-v, --version` | Display version information | |

Exit codes: `0` clean exit / help / version, `1` runtime/startup error, `2` CLI usage error.

## Usage Examples

```sh
bserve
bserve ./public
bserve ./dist --port 3000
bserve ./public --host 0.0.0.0
bserve ./public --watch --open
bserve ./dist --spa --port 4173
bserve ./public --list --quiet
bserve --help
bserve --version
```

> **WSL2 note:** Linux `inotify` events do not fire on Windows 9P mounts (`/mnt/*`). Run `--watch` against a directory on the native WSL2 filesystem (such as `~/projects/...`) for live reload.

## Architecture

See [docs/architecture.md](docs/architecture.md) for the request flow and live-reload design.

```text
src/
├── main.blood          CLI entrypoint providing std.sys.Host and std.os.Libc
├── errors.blood        Typed CLI errors and exit codes
├── config.blood        Config struct, VERSION, IPv4 parser, loopback check
├── cli.blood           CLI argument parser, help text, version string
├── mime.blood          MIME detection, charset decoration, SPA asset check
├── paths.blood         URL decoding, traversal/sensitive-file blocking, containment
├── reload.blood        /__bserve/events constants and HTML script injection
├── watcher.blood       Official watch.Watch wrapper with ignore rules & 80ms coalescing
├── listing.blood       Zero-dependency responsive HTML directory browser
├── static.blood        Request router, static handler, 64 KiB streaming, SPA, 404
├── logger.blood        Colored startup banner, request logs, NO_COLOR/TTY detection
├── server.blood        http.Exchange, http.SseHub, http.Ticker, BoundServer, signals
├── cli_tests.blood     CLI parsing unit tests
├── mime_tests.blood    MIME and SPA extension unit tests
├── paths_tests.blood   URL decoding, traversal, sensitive-file, and fuzz tests
└── server_tests.blood  Static, listing, SPA, symlink, streaming, watch, and TCP tests
```

## Benchmarks

Measured on Ubuntu 24.04 WSL2 (`ext4`), AMD Ryzen AI 9 HX 370 (24 logical CPUs), `blood 0.0.27` release build vs `python3 -m http.server` (`3.14.4`) and `node http.createServer` (`v24.22.1`). See [benchmarks/RESULTS.md](benchmarks/RESULTS.md) for methodology and latency percentiles.

| Server | Startup | RSS | Binary | `c=1` RPS | `c=16` RPS | `c=64` RPS |
|---|---:|---:|---:|---:|---:|---:|
| `bserve` (release) | **18.41 ms** | **3.50 MiB** | **1.60 MiB** | **755.1** | 1,458.7 | **1,504.7** |
| `python3 -m http.server` | 135.42 ms | 23.15 MiB | n/a | 302.6 | 370.1 | 366.7 |
| `node http.createServer` | 246.62 ms | 68.45 MiB | n/a | 337.1 | **1,461.3** | 1,424.1 |

## Security

Read [SECURITY.md](SECURITY.md) and [docs/security.md](docs/security.md).

- Binds to `127.0.0.1` by default and warns on non-loopback addresses.
- Blocks `..` traversal, encoded separators (`%2f`, `%5c`), control/NUL bytes, raw backslashes, dotfiles (`.env`, `.git`, `.ssh`, ...), and common key/credential files (`*.key`, `*.pem`, `id_rsa`, ...), including through symlinks.
- Escapes HTML in directory listings and built-in error pages.
- Does **not** provide TLS/HTTPS and assumes the served root directory is trusted.

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md) and [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md).

## Roadmap

See [ROADMAP.md](ROADMAP.md) for planned post-`v0.1.0` work (TOML config, compression, custom headers, reverse proxy, Markdown preview).

## License

MIT — see [LICENSE](LICENSE).
