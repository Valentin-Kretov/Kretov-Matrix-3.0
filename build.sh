#!/bin/bash
set -eu
source flags.sh
for name in pocket retrieve bench check end2end dev; do
    "$CXX" $CXXFLAGS "$name.cpp" -o "$name"
done
"$CXX" $CXXFLAGS server.cpp $JSONLIB $CRYPTOLIB -o pleroma
