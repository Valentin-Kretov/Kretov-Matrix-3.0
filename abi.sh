set -eu
source flags.sh
mkdir -p tmp results
"$CXX" $CXXFLAGS -fPIC -shared mobile.cpp -o tmp/mobile.so
python abi_test.py >results/abi.log
