import sys,os,shutil
sys.path.insert(0,".")
from g2 import gen
BASE=("Flat vector children's sticker illustration, solid colours, clean dark-brown outlines, soft simple shading, in exactly the same style as the style reference image. No text, no letters, no numbers, no words. Plain white background, centred, nothing cut off, subject fills most of the frame. Reference image 1 is the STYLE reference (colours, outlines, shading). Reference image 2 is Misha, the chipmunk: keep him exactly the same (face, round black glasses, brown and cream fur, striped tail, bright red cartoon gloves on both paws). ")
S="Misha stands facing the viewer with his head tilted to one side, calm attentive eyes. One red-gloved paw is cupped BEHIND his ear on that side, held flat and curved like a little satellite dish, thumb side toward the ear, palm facing forward (NOT a salute: the paw is beside his head, not touching his forehead). Two or three small music notes float in the air near that ear."
if os.path.exists("raw/slushayu.png"): shutil.move("raw/slushayu.png","raw/old_slushayu.png")
print(gen("slushayu",BASE+S,["refs/apple.png","refs/m_tikho.png"]))
