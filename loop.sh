# 데이터 생성 -> 학습 -> 시간 맞춘 비교: ./loop.sh seed 생성초 비교용seed (비교용 seed는 새것으로)
set -e;cd "$(dirname "$0")";PY=.venv/bin/python
$PY gen.py $1 $2 d$1.npz
$PY train.py w$1.bin d*.npz
$PY final.py w$1.bin 2 $3 400
