# 자기 플레이 반복은 효과가 없어 뺐다. 데이터를 만들고 한 번 학습한다: ./loop.sh seed 생성초 학습초
set -e;cd "$(dirname "$0")";PY=.venv/bin/python
$PY gen.py $1 $2 d$1.npz
rm -f net.pt;$PY train.py $3 d*.npz
$PY cmp.py
