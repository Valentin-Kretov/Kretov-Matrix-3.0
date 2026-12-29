set -eu
mkdir -p tmp
trap 'rm -f tmp/million.bin' EXIT
./pocket build tmp/million.bin 1048576
./pocket capacity >results/map.log
