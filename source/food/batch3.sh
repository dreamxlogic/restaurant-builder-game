cd /home/claude/hc/v2; rm -f lay/DONE
for k in 1 2; do for m in duck scallops beef salmon pasta shrimp risotto soup lobster wagyu; do
[ $m != wagyu ] && python3 -u layers.py $m 85 14 >> lay/log 2>&1
python3 -u cook.py $m 85 14 >> lay/log 2>&1
done; done; touch lay/DONE
