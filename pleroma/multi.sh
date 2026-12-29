#!/bin/bash
set -euo pipefail
: >results/exact.log
for BACKEND in avx512 avx2;do
    source flags.sh
    "$CXX" $CXXFLAGS bench.cpp -o bench-"$BACKEND"
    echo "$BACKEND built"
    for n in 65536 1048576 4194304 10485760;do
        for rep in 1 2 3;do if [ "$rep" = 1 ]; then VERIFY=1 ./bench-"$BACKEND" "$n" 2>>results/exact.log;else ./bench-"$BACKEND" "$n"; fi;done
    done >results/"$BACKEND".log
done
