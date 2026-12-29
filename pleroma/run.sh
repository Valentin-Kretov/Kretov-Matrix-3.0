#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
export OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MPLCONFIGDIR="$PWD/.mpl"
mkdir -p results
case "${1:-test}" in
 serve)
    source flags.sh
    "$CXX" $CXXFLAGS server.cpp $JSONLIB $CRYPTOLIB -o pleroma
    exec ./pleroma serve "${2:-8080}";;
 train)
    python train.py >results/fit.jsonl
    python rerank.py >results/info.log
    python domains.py >results/domains.json
    python stack.py >results/stack.log
    python lex.py
    python pack13.py;;
 test) ;;
 *) echo 'Usage: bash run.sh [test|train|serve [port]]' >&2; exit 2;;
esac
mkdir -p tmp
if [ ! -f data/long.ids ];then python restore.py;fi
if [ "${1:-}" = train ]; then python knowledge.py; fi
bash validate.sh
if [ "${SCALE_CONTROLS:-0}" = 1 ]; then bash scale.sh >results/scales.jsonl; fi
python audit.py >results/audit.jsonl
python functional.py >results/functional.jsonl
python algo_test.py >results/algo.jsonl
bash sync_test.sh
python idle.py >results/idle.json
python harvest.py --fixture >results/harvest.log
if [[ $(uname -m) == x86_64 ]]; then bash inspect.sh >results/lut.log; fi
python extra.py >results/extra.json
python robust.py >results/robust.json
if [ "${CLIENT_TEST:-1}" = 1 ] && command -v node >/dev/null; then bash client.sh; fi
if [ "${SUITE:-1}" = 1 ]; then
    python stress.py >results/stress.jsonl
    bash cross.sh
    if grep -qw avx512vbmi /proc/cpuinfo 2>/dev/null && grep -qw avx512_vnni /proc/cpuinfo;then bash multi.sh;fi
    bash san_ring.sh >results/san-ring.log 2>&1
    bash san.sh >results/san.log 2>&1
fi
python report.py |tee results/tables.md
