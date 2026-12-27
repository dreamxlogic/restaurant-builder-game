# go.sh script args -> runs a test, leaves the picture in ../z.png
cd /home/claude/hc/v2; rm -f ../z.png t/a.png; python3 "$@" > t/log 2>&1; grep -E "Error|RENDERED|built|sauce|line [0-9]+," t/log | tail -8; [ -f t/a.png ] && python3 -c "
import cv2;exec(open('grade.py').read().split('if __name__')[0]);cv2.imwrite('../z.png',grade(cv2.imread('t/a.png',-1)))"
