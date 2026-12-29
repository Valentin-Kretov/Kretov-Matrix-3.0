set -eu
export OMP_NUM_THREADS=1
sha256sum -c results/frozen.sha256
bash build.sh
./check >results/check.log
./pocket build
./pocket test >results/jit.tsv
./end2end >results/total.log
python heldout.py >results/unseen.jsonl
python free_test.py >results/code.jsonl
python http_test.py >results/http.log
./bench >results/ppl.log
