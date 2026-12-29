#!/bin/bash
set -euo pipefail
mkdir -p tmp results
list="scalar emu"
if grep -qw avx2 /proc/cpuinfo 2>/dev/null;then list+=" avx2";fi
if grep -qw avx512vbmi /proc/cpuinfo 2>/dev/null && grep -qw avx512_vpopcntdq /proc/cpuinfo 2>/dev/null && grep -qw avx512_vnni /proc/cpuinfo;then list+=" avx512";fi
if [[ $(uname -m) =~ ^(arm64|aarch64)$ ]];then list+=" neon";fi
: >results/cross.log
for BACKEND in $list;do
    source flags.sh
    for target in parity check;do
        "$CXX" $CXXFLAGS "$target.cpp" -o tmp/"$target-$BACKEND"
    done
    tmp/check-"$BACKEND" >>results/cross.log
    tmp/parity-"$BACKEND" >tmp/"$BACKEND".out 2>>results/cross.log
    cmp tmp/scalar.out tmp/"$BACKEND".out
    cmp results/reference12.out tmp/"$BACKEND".out
    sha256sum tmp/"$BACKEND".out >>results/cross.log
done
