#!/bin/bash
# 네이티브 라이브러리(s.so)와, 인자로 wasm을 주면 s.wasm도 빌드
set -e; cd "$(dirname "$0")"
if [ "$(uname -m)" = arm64 ];then F=-mcpu=native;else F=-march=native;fi
c++ -std=c++17 -O3 $F -ffast-math -shared -fPIC solver.cpp -o s.so
if [ "$1" = wasm ];then python3 -m ziglang c++ -target wasm32-wasi -mexec-model=reactor -O3 -msimd128 -ffast-math -fno-exceptions -fno-rtti -s solver.cpp -o s.wasm -Wl,--export=solve,--export=inbuf,--export=pathbuf,--export=pathlen,--export=params;fi
