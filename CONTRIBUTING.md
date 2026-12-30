# Contributing to bserve

Contributions are welcome. `bserve` aims to stay small, fast, simple, and idiomatic in Blood.

## Prerequisites
- Blood compiler `v0.0.27` (see `package.blood`).
- Clang 16+ and LLD linker (`BLOOD_CC` if not on default `PATH`).

## Development Workflow

1. Check types, ownership, and capabilities:
   ```sh
   blood check --all-errors
   ```
2. Run linter:
   ```sh
   blood lint
   ```
3. Run the native test suite:
   ```sh
   blood test --engine native --all-reaching
   ```
4. Build the release binary:
   ```sh
   blood build bserve.main --release -o target/bserve
   ```
5. Smoke-test against the included sample site:
   ```sh
   ./target/bserve ./examples/basic-site --watch
   ```

## Style & Conventions
- Follow Blood `v0.0.27` idioms and `AGENTS.md`.
- Keep changes focused and minimal; avoid speculative abstractions.
- Never silently swallow errors in request handlers or CLI parsing.
- Add tests for every bug fix, CLI flag, or security rule.
- Update documentation if CLI flags or behavior change.
- Use LF (`\n`) line endings.

## Pull Requests
- Describe the problem, the fix, and how you tested it.
- Include actual command output from `blood check`, `blood lint`, and `blood test`.
- Do not add fake metrics, badges, or external dependencies without discussion.
