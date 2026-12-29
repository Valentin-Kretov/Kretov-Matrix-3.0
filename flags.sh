CXX=${CXX:-c++}
case "${BACKEND:-native}" in
 native) arch="-march=native";;
 avx512) arch="-mavx512vbmi -mavx512f -mavx512bw -mavx512vpopcntdq -mavx512vnni -mavx2";;
 avx2) arch="-mavx2";;
 scalar) arch="-DPL_SCALAR";;
 emu) arch="-DPL_NEON_EMU";;
 neon) arch="-march=armv8-a+simd";;
 *) exit 2;;
esac
CXXFLAGS="-std=c++20 -Wall -Wextra -Werror -O3 -ffp-contract=off $arch"
JSONLIB="-ljson-c"
if [ "$(uname)" = Linux ] && [ -f /usr/lib/x86_64-linux-gnu/libjson-c.so.5 ];then JSONLIB="-l:libjson-c.so.5";fi
CRYPTOLIB="-lcrypto"; if [ "$(uname)" = Darwin ];then CRYPTOLIB="";fi
