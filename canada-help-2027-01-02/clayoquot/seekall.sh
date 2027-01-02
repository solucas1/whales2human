export PYTHONPATH=/home/user/up/experiments/pacific-boxes PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=1
cd /home/user/onc; mkdir -p seek
head -16 weeks.txt | while read d || [ -n "$d" ]; do
 [ -f seek/$d.done ] && continue
 e=$(date -d "$d +7 days" +%F)
 python3 /home/user/up/experiments/pacific-boxes/seek.py CQSH $d $e 3 seek/$d.csv H2 && touch seek/$d.done; echo $d $(date +%T)
done
