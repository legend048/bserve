# bserve Implementation Tasks

## Phase 1 — Foundation
- [x] Install Blood `v0.0.27` compiler and Clang/LLD 18.1.8 toolchain in WSL2 user-space
- [x] Inspect built-in Blood guides, `std`, `http`, `watch`, and `html` APIs
- [x] Initialize `bserve` package (`package.blood`, `package.lock`) with `html`, `http`, and `watch`
- [x] Implement error types (`src/errors.blood`) and config (`src/config.blood`)
- [x] Implement CLI argument parser (`src/cli.blood`)
- [x] Build working HTTP server (`src/main.blood`, `src/server.blood`)

## Phase 2 — Static Serving & Security
- [x] Implement MIME detection and asset extension helpers (`src/mime.blood`)
- [x] Implement URL decoding, normalization, traversal & sensitive-file blocking (`src/paths.blood`)
- [x] Implement static file serving, index resolution, custom 404, GET/HEAD, and `64 KiB` chunked streaming (`src/static.blood`)

## Phase 3 — Developer Experience
- [x] Implement colored terminal logger with measured timings and `NO_COLOR`/TTY handling (`src/logger.blood`)
- [x] Implement live reload script injection and SSE endpoint (`src/reload.blood`)
- [x] Implement recursive filesystem watcher with debouncing and ignore rules (`src/watcher.blood`)
- [x] Implement responsive light/dark HTML directory listing with escaping (`src/listing.blood`)
- [x] Implement SPA fallback and `--open` browser launch

## Phase 4 — Quality & Testing
- [x] Unit tests: CLI, MIME, paths/security (including randomized traversal fuzz loop)
- [x] Integration tests: static serving, binary files, HEAD parity, directory listing + XSS escaping, SPA fallback, symlink containment, `1.25 MiB` streaming, watcher + SSE, real-TCP concurrency & graceful shutdown
- [x] Pass `blood check --all-errors`, `blood lint` (0 findings), `blood test --engine native --all-reaching` (24/24 passed)
- [x] Build native release executable `target/bserve` (1.60 MiB stripped) and smoke-test against `examples/basic-site`
- [x] Run reproducible benchmarks vs Python HTTP server and Node.js (`benchmarks/RESULTS.md`)

## Phase 5 — Open-Source Release
- [x] Write `README.md`, `AGENTS.md`, `CHANGELOG.md`, `ROADMAP.md`, `CONTRIBUTING.md`, `CODE_OF_CONDUCT.md`, `SECURITY.md`
- [x] Write `docs/architecture.md`, `docs/security.md`, `docs/windows.md`
- [x] Add GitHub Actions (`ci.yml`, `release.yml`), issue/PR templates, and install scripts
- [x] Sync complete project to WSL native folder `/home/prakhar/projects/bserve` and verify parity
- [x] Verify CI matrix on GitHub Actions (Linux x86_64, Linux arm64, macOS arm64)
- [ ] Verify native Windows build once LLVM + MSVC Build Tools are available
