#!/usr/bin/env bash
set -eo pipefail
cd "$(dirname "$0")"
url=http://127.0.0.1:8080/
system=$(uname -s)
cpu=$(uname -m)
if [ "$system" = Darwin ];then
  export CXX=clang++
  xcode-select -p >/dev/null || { echo "Run xcode-select --install"; exit 1; }
  command -v brew >/dev/null || { echo "Homebrew required for json-c"; exit 1; }
  brew list json-c >/dev/null 2>&1 || brew install json-c
  prefix="$(brew --prefix json-c)"
  export CPATH="$prefix/include${CPATH:+:$CPATH}"
  export LIBRARY_PATH="$prefix/lib${LIBRARY_PATH:+:$LIBRARY_PATH}"
elif [ -z "${TERMUX_VERSION:-}" ] && command -v apt-get >/dev/null;then
  if ! dpkg-query -W -f='${Status}\n' g++ libjson-c-dev libssl-dev python-is-python3 libseccomp2 2>/dev/null | grep -c 'install ok installed' | grep -qx 5;then
    admin=()
    if [ "$(id -u)" != 0 ];then admin=(sudo);fi
    "${admin[@]}" apt-get update
    "${admin[@]}" apt-get install -y g++ libjson-c-dev libssl-dev python-is-python3 libseccomp2
  fi
fi
if [ -z "${BACKEND:-}" ];then
 case "$cpu" in
  arm64|aarch64) BACKEND=neon;;
  x86_64) BACKEND=native
    if [ -r /proc/cpuinfo ];then
      if grep -qw avx2 /proc/cpuinfo;then BACKEND=avx2;fi
      if grep -qw avx512vbmi /proc/cpuinfo && grep -qw avx512_vpopcntdq /proc/cpuinfo && grep -qw avx512_vnni /proc/cpuinfo;then BACKEND=avx512;fi
    fi;;
  *) BACKEND=scalar;;
 esac
fi
source flags.sh
binary="./pleroma-$system-$cpu-$BACKEND"
echo "PLEROMA-27 Ω 13.1  /  $cpu  /  $BACKEND"
if [ -f "./bin/$system-$cpu" ];then
 binary="./bin/$system-$cpu"
 chmod +x "$binary"
elif [ ! -x "$binary" ] || [ -n "$(find . -maxdepth 1 \( -name '*.hpp' -o -name server.cpp -o -name flags.sh \) -newer "$binary" -print -quit)" ];then
 "$CXX" $CXXFLAGS server.cpp $JSONLIB $CRYPTOLIB -o "$binary.tmp"
 mv "$binary.tmp" "$binary"
fi
"$binary" serve 8080 &
pid=$!
trap 'kill "$pid" 2>/dev/null || true' EXIT
for i in {1..100};do
 kill -0 "$pid" || exit 1
 if (echo >/dev/tcp/127.0.0.1/8080) 2>/dev/null;then break;fi
 sleep .1
done
if [ -z "${NO_BROWSER:-}" ];then
 if [ "$system" = Darwin ];then open "$url"
 elif command -v termux-open-url >/dev/null;then termux-open-url "$url"
 elif command -v explorer.exe >/dev/null;then explorer.exe "$url" || true
 elif command -v xdg-open >/dev/null;then xdg-open "$url" || true
 else echo "$url";fi
fi
wait "$pid"
