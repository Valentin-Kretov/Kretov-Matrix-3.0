set -eu
export OMP_NUM_THREADS=1 ASAN_OPTIONS=detect_leaks=0 UBSAN_OPTIONS=halt_on_error=1
flags="-std=c++20 -Wall -Wextra -Werror -O1 -g -march=native -ffp-contract=off -no-pie -fsanitize=address,undefined -fno-omit-frame-pointer"
g++ $flags check.cpp -o check-san
./check-san
g++ $flags server.cpp -l:libjson-c.so.5 -lcrypto -o server-san
BINARY=./server-san python http_test.py
echo 'ASan and UBSan OK; LSan disabled'
