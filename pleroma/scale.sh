set -eu
for n in 65536 1048576; do python scale.py llama "$n"; done
for n in 65536 1048576 4194304 10485760; do python scale.py rwkv "$n"; done
