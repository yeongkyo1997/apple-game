F="d1.npz d2.npz"
for it in 1 2 3 4 5;do
 for i in 1 2;do python3 gen.py $((it*10+i)) 200 1 .3 1 2 e$it$i.npz & done;wait
 F="$F e${it}1.npz e${it}2.npz"; rm -f net.pt
 python3 train.py 50 $F | tail -3|head -1
 echo "== iter $it"; python3 cmp.py | grep -v 200
 cp w.bin w$it.bin
done
