set -eu
source flags.sh
mkdir -p tmp results
"$CXX" $CXXFLAGS sync.cpp $CRYPTOLIB -o sync
dir=$(mktemp -d "$PWD/tmp/sync.XXXXXX")
trap 'rm -rf "$dir"' EXIT
./sync test "$dir/cycles" >results/ring.log
printf 'kinetic energy\n0.85 0.9 -0.02\n'| ./sync add "$dir/one"
if printf 'mass\n-1 1\n'| ./sync add "$dir/one";then exit 1;fi
./sync export "$dir/one" >"$dir/out"
test "$(wc -c <"$dir/out")" -eq 128
./sync import "$dir/two" <"$dir/out"
./sync export "$dir/two" >"$dir/copy"
cmp "$dir/out" "$dir/copy"
python - "$dir/out" <<'PY'
from pathlib import Path
import sys,hashlib
p=Path(sys.argv[1])
b=bytearray(p.read_bytes())
assert hashlib.sha256(b[:96]).digest()==b[96:]
b[0]^=1
p.write_bytes(b)
PY
if ./sync import "$dir/two" <"$dir/out";then exit 1;fi
echo 'SHA256, export/import, corruption and bipolar cancellation OK' >>results/ring.log
