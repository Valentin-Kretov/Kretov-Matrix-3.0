set -eu
mkdir -p tmp results
for BACKEND in avx2 avx512;do
    source flags.sh
    "$CXX" $CXXFLAGS -c lut_audit.cpp -o tmp/lut.o
    objdump -d tmp/lut.o >tmp/lut.asm
    grep -E 'vpermb|vpshufb' tmp/lut.asm |head -1
    if grep -Ei '[[:space:]](v?p?i?mul|v?f(n?madd|n?msub))' tmp/lut.asm; then exit 1;fi
    echo "$BACKEND dot: no MUL/FMA"
done
