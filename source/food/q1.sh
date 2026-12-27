for m in ravioli cauli burrata; do python3 run8.py $m 85 14 2>&1 | grep --line-buffered -v "^[0-9][0-9]:\|^Fra\|^$" >> q1.log; done
