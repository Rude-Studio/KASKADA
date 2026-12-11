#!/bin/sh
set -eu

PROJECT_ROOT=$(CDPATH= cd -- "$(dirname -- "$0")/../.." && pwd)
SCRIPT_DIR="$PROJECT_ROOT/work/bench"
DOWNLOAD_DIR="$PROJECT_ROOT/work/deps/packages"
EXTRACT_DIR="$PROJECT_ROOT/work/deps/extracted"
mkdir -p "$DOWNLOAD_DIR" "$EXTRACT_DIR"
cd "$DOWNLOAD_DIR"

# Download only pinned, public Ubuntu binary packages. This does not install them.
apt-get download \
  'libgmp10=2:6.3.0+dfsg-5ubuntu2' \
  'libgmp-dev=2:6.3.0+dfsg-5ubuntu2' \
  'libflint-dev=3.4.0-1' \
  'libflint22=3.4.0-1' \
  'libpari-dev=2.17.3-1' \
  'libpari-gmp-tls9=2.17.3-1' \
  'pari-gp=2.17.3-1' \
  'libmpfr6=4.2.2-3' \
  'libmpfr-dev=4.2.2-3'
sha256sum -c "$SCRIPT_DIR/SHA256SUMS"
while read -r checksum package; do
  dpkg-deb -x "./$package" "$EXTRACT_DIR"
done < "$SCRIPT_DIR/SHA256SUMS"
echo "Verified packages extracted to work/deps/extracted; nothing was installed."
