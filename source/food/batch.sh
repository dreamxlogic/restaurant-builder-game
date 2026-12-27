cd /home/claude/hc/v2
cd /home/claude/hc/v2; true
one(){ python3 -u plates.py 85 20 $1 $2 "${@:3}" >> out/log 2>&1; }
W(){ for g in "$@"; do echo -n "$g:white $g:stone "; done; }
for k in 1 2 3; do
one scallops butter $(W citrus caviar asparagus carrots none); one beef jus $(W rosemary cress asparagus carrots none); one scallops carrot $(W citrus caviar asparagus carrots none); one beef carrot $(W rosemary cress asparagus carrots none)
one scallops pea $(W citrus caviar asparagus carrots none); one beef butter $(W rosemary cress asparagus carrots none); one scallops jus $(W asparagus carrots none); one beef pea $(W asparagus carrots none)
done; touch out/DONE
