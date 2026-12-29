set -eu
mkdir -p tmp
dir=$(mktemp -d "$PWD/tmp/san.XXXXXX")
trap 'rm -rf "$dir"' EXIT
g++ -std=c++20 -DNO_TRACK_NEW -Wall -Wextra -Werror -O1 -g -march=native -ffp-contract=off -no-pie -fsanitize=address,undefined -fno-omit-frame-pointer sync.cpp -lcrypto -o "$dir/test"
ASAN_OPTIONS=detect_leaks=${LSAN:-0} UBSAN_OPTIONS=halt_on_error=1 "$dir/test" test "$dir/file"
echo "Ring ASan UBSan OK, detect_leaks=${LSAN:-0}"
