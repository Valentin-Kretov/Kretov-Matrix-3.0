set -eu
base=$(cd "${1:-../v12}" && pwd)
here=$PWD
mkdir -p tmp results
sed 's/j<32/j<256/;s/<<32\//<<256\//' "$base/bench.cpp" >tmp/base256.cpp
for BACKEND in avx512 avx2;do
    source flags.sh
    "$CXX" $CXXFLAGS -I"$base" tmp/base256.cpp -o tmp/v12
    "$CXX" $CXXFLAGS bench.cpp -o tmp/v13
    for i in 1 2 3;do
        (cd "$base"; "$here/tmp/v12" 10485760)
        tmp/v13 10485760
    done >results/paired-$BACKEND.log
done
