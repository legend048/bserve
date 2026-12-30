# Security Policy

## Scope
`bserve` is a **local development server**. It is **not** intended or audited for production internet exposure.

Do not expose `bserve` directly to the public internet, untrusted clients, or sensitive directories.

## Built-In Protections
- Binds to `127.0.0.1` by default and prints a warning when bound to a non-loopback address.
- Percent-decodes URL paths once and rejects control bytes, NUL bytes, backslashes, `#`, and malformed escapes.
- Rejects `..` path traversal attempts and encoded path separators (`%2f`, `%5c`).
- Canonicalizes resolved paths and verifies containment within the configured root directory.
- Blocks dotfiles (`.env`, `.git`, `.ssh`, `.htaccess`, etc.) and common credential/key files (`*.key`, `*.pem`, `id_rsa`, etc.) by default, including through symlinks.
- Blocks Windows reserved device names (`CON`, `PRN`, `AUX`, `NUL`, `COM1..9`, `LPT1..9`) and NTFS stream colons.
- Escapes HTML text and attributes in directory listings and built-in error pages.
- Sets `X-Content-Type-Options: nosniff` on static and generated responses.
- Enforces bounded HTTP head, header count, body size, connection count, and timeouts.

## Known Security Limitations
- No TLS / HTTPS support.
- Intermediate-directory TOCTOU: because `std.sys.Fs` currently performs path-based resolution rather than `openat(..., O_NOFOLLOW | O_DIRECTORY)`, `bserve` assumes the served root directory is trusted and not concurrently swapped by untrusted local writers.
- Pre-alpha language/runtime: Blood `v0.0.27` is pre-1.0 and unaudited.

## Reporting a Vulnerability
Do **not** open a public issue for security vulnerabilities. Report privately to the repository maintainer with:
1. Affected version and platform.
2. Minimal reproduction steps or HTTP request.
3. Expected vs actual behavior and impact.
