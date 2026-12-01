import sys,os,re
sys.path.insert(0,".")
from g2 import gen
from scenes11 import S
from concurrent.futures import ThreadPoolExecutor
BASE=("Flat vector children\x27s sticker illustration, solid colours, clean dark-brown outlines, soft simple shading, in exactly the same style as the style reference image. {TXT}Plain white background, centred, nothing cut off, subject fills most of the frame. ")
NOTXT="No text, no letters, no numbers, no words. "; NUM="Numbers are allowed, but no words or letters. "
DESC={"apple":"the STYLE reference (colours, outlines, shading)","misha":"Misha, the chipmunk: keep him exactly the same (face, round black glasses, brown and cream fur, striped tail, bright red cartoon gloves on both paws). No log, no acorn, no ground unless the scene says so","tima":"Tima: keep him exactly the same","mom":"Mom: keep her exactly the same","you":"the gesture of pointing straight at the viewer / red glove, to copy","vchyera":"the existing YESTERDAY picture"}
def prompt(i,scene,refs):
    refs=["apple"]+[r if r!="misha" else "m_tikho" for r in refs]
    desc=" ".join("Reference image %d is %s."%(k+1,DESC["misha" if r=="m_tikho" else r]) for k,r in enumerate(refs))
    scene=re.sub(r"Reference image 2 is the existing YESTERDAY picture: ","",scene)
    txt=NUM if i in ("sivodnya","zaftra","vaskrisyen_ye","panidyel_nik","ftornik","srida","pyatnitsa","subota") else NOTXT
    return BASE.replace("{TXT}",txt)+desc+" "+scene,refs
def job(i):
    if os.path.exists("raw/%s.png"%i): return 0
    scene,r=S[i]; p,refs=prompt(i,scene,r)
    return gen(i,p,["refs/%s.png"%x for x in refs]) or 0
ids=list(S)
with ThreadPoolExecutor(3) as ex: cs=list(ex.map(job,ids))
print("DONE total $",round(sum(cs),3),flush=True)
