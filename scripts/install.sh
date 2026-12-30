#!/bin/sh
# SHA-256 verified installer for bserve release binaries.
# Set BSERVE_REPO="owner/bserve" once a public GitHub release exists.
set -eu

VERSION="${BSERVE_VERSION:-0.1.0}"
REPO="${BSERVE_REPO:-}"
INSTALL_DIR="${BSERVE_INSTALL_DIR:-$HOME/.local/bin}"

if [ -z "$REPO" ]; then
  echo "bserve-install: set BSERVE_REPO=<owner>/<repo> to download a published release" >&2
  echo "or build from source with: blood build bserve.main --release -o \"$INSTALL_DIR/bserve\"" >&2
  exit 1
fi

platform=$(uname -sm)
case "$platform" in
  "Linux x86_64") target="linux-x86_64" ;;
  "Linux aarch64") target="linux-arm64" ;;
  "Darwin arm64") target="macos-arm64" ;;
  "Darwin x86_64") target="macos-x86_64" ;;
  *) echo "bserve-install: unsupported platform: $platform" >&2; exit 1 ;;
esac

archive="bserve-${VERSION}-${target}.tar.gz"
base="https://github.com/${REPO}/releases/download/v${VERSION}"
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT

curl -fsSL "$base/$archive" -o "$tmp/$archive"
curl -fsSL "$base/SHA256SUMS.txt" -o "$tmp/SHA256SUMS.txt"

(
  cd "$tmp"
  grep "  $archive\$" SHA256SUMS.txt > archive.sha256
  if command -v sha256sum >/dev/null 2>&1; then
    sha256sum -c archive.sha256
  else
    shasum -a 256 -c archive.sha256
  fi
)

mkdir -p "$INSTALL_DIR"
tar -xzf "$tmp/$archive" -C "$tmp"
install -m 0755 "$tmp/bserve" "$INSTALL_DIR/bserve"
echo "Installed bserve v${VERSION} to ${INSTALL_DIR}/bserve"
