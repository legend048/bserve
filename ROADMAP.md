# Roadmap

## v0.1.0 (Current)
- Static HTTP/1.1 file server built natively in Blood (`v0.0.27`).
- Full CLI interface, colored terminal output, and graceful shutdown.
- Live reload via official `watch` package and Server-Sent Events.
- Responsive light/dark HTML directory listing with strict escaping.
- SPA fallback routing.
- Traversal, dotfile, sensitive-file, and symlink containment protections.
- Automated tests, CI workflows, and reproducible benchmarks.

## Future (Post-v0.1.0)
- Optional configuration file support (TOML).
- Gzip/Brotli response compression for static assets.
- Custom response headers via CLI flags.
- Reverse proxy forwarding for local API development.
- Built-in Markdown preview mode.
- Full multi-platform release verification (Linux x86_64, Linux arm64, macOS arm64, Windows x86_64).
- Package manager distribution once pre-built release binaries are published.
