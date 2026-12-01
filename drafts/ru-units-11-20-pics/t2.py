import sys
sys.path.insert(0,".")
from g2 import gen
from concurrent.futures import ThreadPoolExecutor
BASE=("Flat vector children\x27s sticker illustration, solid colours, clean dark-brown outlines, soft simple shading, in exactly the same style as the style reference image. {TXT}Plain white background, centred, nothing cut off, subject fills most of the frame. ")
NOTXT="No text, no letters, no numbers, no words. "; NUM="Numbers are allowed, but no words or letters. "
J={
"chitvyerk":(NUM,"Reference image 1 is the STYLE reference (colours, outlines, shading). A wall calendar page for one month, spiral binding on top, a red header band. Below it a grid of 7 columns and 5 rows with the numbers: row 1: 1 2 3 4 5 6 7; row 2: 8 9 10 11 12 13 14; row 3: 15 16 17 18 19 20 21; row 4: 22 23 24 25 26 27 28; row 5: 29 30. The numbers in the first column (1, 8, 15, 22, 29) and in the last column (7, 14, 21, 28) are RED, all other numbers dark brown. No weekday names, no letters, no words. ONE tall pill-shaped bright blue outline (a rounded rectangle) encloses the whole FIFTH column, that is exactly the numbers 5, 12, 19 and 26, from top to bottom, and no other numbers.",["apple"]),
"sichas":(NOTXT,"Reference image 1 is the STYLE reference (colours, outlines, shading). Reference image 2 is Misha, the chipmunk: keep him exactly the same (face, round black glasses, brown and cream fur, striped tail, bright red cartoon gloves on both paws). Misha stands upright facing the viewer, holding up his left forearm to show a BIG, oversized wristwatch with a large round clock face (clock hands, no numbers), and his other paw points one finger directly at the watch. A few small emphasis lines around the watch. Nothing else in the scene: no log, no acorn, no ground.",["apple","m_tikho"]),
}
def job(k):
    t,s,r=J[k]; return gen(k,BASE.replace("{TXT}",t)+s,["refs/"+x+".png" for x in r])
with ThreadPoolExecutor(2) as ex: c=list(ex.map(job,J))
print("total",sum(x or 0 for x in c))
