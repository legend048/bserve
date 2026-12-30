# Changelog

All notable changes to `bserve` will be documented in this file.

The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [0.1.0] - 2026-12-30

### Added
- Native static HTTP/1.1 development server written in Blood (`v0.0.27`).
- CLI with `[DIR]`, `-p`/`--port`, `-H`/`--host`, `-w`/`--watch`, `-o`/`--open`, `--spa`, `--list`, `-q`/`--quiet`, `--no-color`, `-h`/`--help`, and `-v`/`--version`.
- MIME type detection for web assets with UTF-8 charset decoration and fallback to `std.mime.from_path` / `application/octet-stream`.
- `GET` and `HEAD` support with accurate `Content-Length`, `ETag`, `Last-Modified`, conditional `304 Not Modified`, single byte ranges (`206`), automatic `index.html` resolution, trailing-slash redirects (`308`), custom `404.html`, empty files, binary files, URL-encoded paths, and `64 KiB` chunked streaming for files over `1 MiB`.
- Live reload (`--watch`) using Blood's official `watch` package and Server-Sent Events (`/__bserve/events`) with `80ms` event coalescing, ignore rules (`.git`, `node_modules`, editor swap files), automatic client reconnection, and in-memory HTML script injection without touching files on disk.
- Responsive, zero-dependency HTML directory browser (`--list`) with light/dark mode, parent navigation, human-readable sizes, modification dates, URL-encoded links, and HTML escaping.
- Single-page application fallback (`--spa`) that serves `index.html` for navigation routes while returning `404` for missing static assets.
- Colored terminal startup banner, request logs with measured durations, reload notifications, `NO_COLOR`/`TERM=dumb`/TTY detection, and non-loopback bind warning.
- Path security: percent-decoding, control/NUL/backslash rejection, traversal blocking, symlink containment verification, dotfile and sensitive key/credential blocking, and Windows reserved filename guards.
- Graceful shutdown on `SIGINT` and `SIGTERM`.
- Unit, randomized path fuzz, and integration tests using Blood's native test runner.
- Reproducible benchmark script comparing `bserve` against Python and Node.js static servers.
- GitHub Actions CI and release workflow templates pinned to Blood `v0.0.27`.
