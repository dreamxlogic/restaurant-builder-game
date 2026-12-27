cd /home/claude/hc/v2; rm -f lay/DONE lay/DONE1
python3 -u cook.py shrimp 85 14 >> lay/log 2>&1
python3 -u cook.py soup 85 14 >> lay/log 2>&1
touch lay/DONE1
for k in 1 2; do python3 -u layers.py lobster 85 14 >> lay/log 2>&1; python3 -u cook.py lobster 85 14 >> lay/log 2>&1; python3 -u cook.py wagyu 85 14 >> lay/log 2>&1; done; touch lay/DONE
