cd /home/claude/hc/v2; rm -f out/DONE2
one(){ python3 -u plates2.py 85 14 $1 $2 "${@:3}" >> out/log2 2>&1; }
W(){ for g in "$@"; do echo -n "$g:white $g:stone "; done; }
for k in 1 2 3; do
one duck orange $(W kumquat mush asparagus carrots none); one salmon pea $(W caviar dill asparagus carrots none); one shrimp saffron $(W chili citrus asparagus carrots none)
one pasta tomato $(W basil parm); one risotto parm $(W mush parm); one soup pumpkin $(W seeds croutons)
one duck jus $(W kumquat mush asparagus carrots none); one salmon butter $(W caviar dill asparagus carrots none); one shrimp pea $(W chili citrus asparagus carrots none)
one pasta pesto $(W basil parm); one risotto saffron $(W mush parm); one soup pea $(W seeds croutons); one soup beet $(W seeds croutons)
one duck carrot $(W asparagus carrots none); one salmon carrot $(W asparagus carrots none); one shrimp butter $(W asparagus carrots none)
done; touch out/DONE2
