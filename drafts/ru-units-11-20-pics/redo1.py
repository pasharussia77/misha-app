import sys,os,shutil
sys.path.insert(0,".")
from g2 import gen
from concurrent.futures import ThreadPoolExecutor
BASE=("Flat vector children\x27s sticker illustration, solid colours, clean dark-brown outlines, soft simple shading, in exactly the same style as the style reference image. {T}Plain white background, centred, nothing cut off, subject fills most of the frame. Reference image 1 is the STYLE reference (colours, outlines, shading). ")
NT="No text, no letters, no numbers, no words. "
TI="Reference image 2 is Tima, a boy HEDGEHOG with a brown spiky back, tan face, no glasses: keep him exactly the same, he is NOT a chipmunk. Tima stands upright on his two hind legs like a person, front paws free. "
J={
"u_nivo":(NT,["apple","t_idyot_24"],TI+"Tima holds a wrapped gift box with a ribbon in both front paws, happy."),
"spit":(NT,["apple","t_idyot_24"],TI+"Tima sleeps sitting upright, leaning on a big pillow, eyes closed, a few Z letters floating above."),
"yest2":(NT,["apple","t_idyot_24"],TI+"Tima eats from a bowl, holding a spoon, happy."),
"nimnoga":(NT,["apple"],"A single red cartoon-gloved hand seen from the side, only the thumb and index finger raised, almost touching, with a small visible gap between their tips; the rest of the glove is a closed fist. Simple, centred."),
"zaftra":("Numbers are allowed, but no words or letters. ",["apple","vchyera"],"Reference image 2 is the existing YESTERDAY picture: keep its calendar-strip style (tear-off calendar pages with numbers). Draw TOMORROW: five pages numbered 21 22 23 24 25 left to right. Page 23 is clearly the BIGGEST and brightest of all five. Page 22 is the second biggest. Pages 21, 24 and 25 are small and faded gray. A curved red arrow goes FORWARD (to the right) from page 22 to page 23."),
"galava":(NT,["apple"],"A generic person drawn as a simple outline figure with NO face (blank head, no eyes, no nose, no mouth), standing facing the viewer. The head is plain light skin color but surrounded by a bold bright red ring outline with a soft red glow, so the head is highlighted; the rest of the body is a plain outline."),
}
for k in J:
    if os.path.exists("raw/%s.png"%k): shutil.move("raw/%s.png"%k,"raw/old1_%s.png"%k)
def job(k):
    t,r,s=J[k]; return gen(k,BASE.replace("{T}",t)+s,["refs/%s.png"%x for x in r]) or 0
with ThreadPoolExecutor(3) as ex: c=list(ex.map(job,J))
print("total",round(sum(c),3))
