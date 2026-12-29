#!/data/data/com.termux/files/usr/bin/bash
set -eu
cd "$(dirname "$0")"
pkg install -y clang python json-c openssl
export CXX=clang++ TERMUX_VERSION=${TERMUX_VERSION:-termux}
exec bash START_LINUX_MAC.sh
