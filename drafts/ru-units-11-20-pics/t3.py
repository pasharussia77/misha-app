import sys
sys.path.insert(0,".")
from g2 import gen
from concurrent.futures import ThreadPoolExecutor
BASE=("Flat vector children\x27s sticker illustration, solid colours, clean dark-brown outlines, soft simple shading, in exactly the same style as the style reference image. No text, no letters, no numbers, no words. Plain white background, centred, nothing cut off, subject fills most of the frame. ")
C="Reference image 1 is the STYLE reference (colours, outlines, shading). Reference image 2 is Misha, the chipmunk: keep him exactly the same (face, round black glasses, brown and cream fur, striped tail, bright red cartoon gloves on both paws). "
J={
"sichas_a":C+"Misha stands upright facing the viewer. His left arm is bent naturally at the elbow with the forearm held horizontally across his belly, the red-gloved paw relaxed and hanging naturally at the end of it, and a BIG round wristwatch with a large clock face (hands, no numbers) strapped on the wrist, face turned toward the viewer. His right arm is bent and his right paw points one finger straight at the watch. Both arms and paws look anatomically natural, no twisted wrists. Nothing else in the scene: no log, no acorn, no ground.",
"sichas_b":C+"Misha stands upright and looks down at his left wrist, head tilted slightly down. His left forearm is held up in front of his chest in a natural relaxed pose, a BIG round wristwatch with a large clock face (hands, no numbers) strapped on the wrist, clearly visible. His right paw points one finger at the watch. Natural anatomy, no twisted wrists. Nothing else in the scene: no log, no acorn, no ground.",
}
def job(k): return gen(k,BASE+J[k],["refs/apple.png","refs/m_tikho.png"])
with ThreadPoolExecutor(2) as ex: c=list(ex.map(job,J))
print("total",sum(x or 0 for x in c))
