# Security Model

`bserve` is designed as a safe-by-default **local development server**, not a production internet server.

## Threat Model & Defenses

### Path Traversal & Malformed URLs
- Request targets must start with `/`.
- Control bytes (`< 0x20`, `0x7F`), `#` fragments, and raw backslashes (`\`) are rejected with `400 Bad Request`.
- Each path segment is percent-decoded once via `std.url.decode_segment`. Invalid escapes, invalid UTF-8, decoded NUL bytes, and decoded control bytes are rejected with `400 Bad Request`.
- Encoded path separators (`%2f`, `%5c`) and any `..` segment are rejected as blocked (`404 Not Found` so filesystem existence is never leaked).

### Hidden & Sensitive Files
Every segment of both the requested path and the canonicalized resolved path is checked against:
- Any leading dot (`.env`, `.env.local`, `.git`, `.ssh`, `.htaccess`, `.DS_Store`, etc.).
- Common private key and credential filenames (`id_rsa`, `id_ed25519`, `id_ecdsa`, `id_dsa`, `authorized_keys`, `known_hosts`, `shadow`, `passwd`).
- Common key/keystore extensions (`.pem`, `.key`, `.p12`, `.pfx`, `.kdbx`, `.jks`, `.keystore`).

### Symbolic Link Containment
- Candidate paths are canonicalized with `std.sys.Fs.resolve`.
- The resolved path must remain strictly beneath (or equal to, for `/`) the canonicalized root directory (`std.path.is_under_in`).
- Every relative segment of the resolved path is re-checked against dotfile and sensitive-file rules, preventing symlink bypasses such as `public.txt -> .env`.
- Files are opened with `std.sys.OpenHow.ReadNonBlockNoFollow` and checked to be regular files (`FileKind.File`).

### Output Escaping & Headers
- Directory listings and built-in error pages escape HTML text via `html.escape_text` and URL attributes via `std.url.encode_component` + `html.escape_attr`.
- Responses include `X-Content-Type-Options: nosniff`.
- Non-loopback bindings display a warning banner on startup.

### Resource Bounds
- `max_head`: `8 KiB`
- `max_headers`: `64`
- `max_body`: `64 KiB`
- `max_conns`: `1024`
- `idle_ms`: `30s`, `read_progress_ms`: `10s`, `write_ms`: `30s`, `linger_ms`: `2s`, `drain_ms`: `2s`

## Known Limitations
- **No TLS / HTTPS:** Do not transmit secrets or expose to untrusted networks.
- **Intermediate-directory TOCTOU:** `std.sys.Fs` currently uses path-based resolution rather than handle-relative `openat(..., O_NOFOLLOW | O_DIRECTORY)`. Only serve trusted local directories.
- **Pre-alpha compiler:** Blood `v0.0.27` is pre-1.0 and unaudited.
