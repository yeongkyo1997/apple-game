#!/bin/bash
# 판 크기별로 네이티브 라이브러리(s_10x17.so 등)와, 인자로 wasm을 주면 WASM도 빌드
set -e; cd "$(dirname "$0")"
PY=python3;[ -x .venv/bin/python ]&&PY=.venv/bin/python
if [ "$(uname -m)" = arm64 ];then F=-mcpu=native;else F=-march=native;fi
for S in 10x17 15x25;do
D="-DROWS=${S%x*} -DCOLS=${S#*x}"
c++ -std=c++17 -O3 $F $D -ffast-math -shared -fPIC solver.cpp -o s_$S.so
if [ "$1" = wasm ];then $PY -m ziglang c++ $D -target wasm32-wasi -mexec-model=reactor -O3 -msimd128 -ffast-math -fno-exceptions -fno-rtti -s solver.cpp -o s_$S.wasm -Wl,--export=solve,--export=inbuf,--export=pathbuf,--export=pathlen,--export=params;fi
done
