import sys,os,shutil
sys.path.insert(0,".")
from g2 import gen
from concurrent.futures import ThreadPoolExecutor
BASE=("Flat vector children's sticker illustration, solid colours, clean dark-brown outlines, soft simple shading, in exactly the same style as the style reference image. {T}Plain white background, centred, nothing cut off, subject fills most of the frame. Reference image 1 is the STYLE reference (colours, outlines, shading). ")
NT="No text, no letters, no numbers, no words. "
MI="Reference image 2 is Misha, the chipmunk: keep him exactly the same (face, round black glasses, brown and cream fur, striped tail, bright red cartoon gloves on both paws). "
TI="Reference image 2 is Tima, a boy HEDGEHOG with a brown spiky back, tan face, no glasses: keep him exactly the same, he is NOT a chipmunk. Tima stands upright on his two hind legs like a person, front paws free. "
KEY="a small ordinary brass house key"
J={}
J["u_minya"]=(NT,["apple","m_tikho"],MI+"Misha stands upright and holds "+KEY+" in one red-gloved paw, held up in front of his chest, relaxed smile. The key is small, plain and not the focus.")
J["u_tibya"]=(NT,["apple","you"],"Reference image 2 is the gesture of a red-gloved hand pointing one finger straight at the viewer, to copy. Draw that pointing hand, and next to it, small, "+KEY+" floating. The key is small and plain, the hand is the main subject.")
J["u_nivo"]=(NT,["apple","t_idyot_24"],TI+"Tima holds "+KEY+" in one front paw, relaxed smile. The key is small, plain and not the focus.")
J["u_niyo"]=(NT,["apple","mom"],"Reference image 2 is Mom: keep her exactly the same. Mom holds "+KEY+" in one hand at chest height, smiling. The key is small, plain and not the focus.")
J["ustal"]=(NT,["apple","m_tikho"],MI+"Misha yawns widely and covers his open mouth with one red-gloved paw (the paw is flat over the mouth, like a person politely covering a yawn), the other arm hanging down, drooping shoulders, heavy half-closed eyelids, a little tired cloud above his head.")
J["f_khakyey"]=(NT,["apple"],"An ice hockey rink seen at a slight angle from above: a large smooth white ice surface with a red center line, blue lines and a face-off circle, a low rounded white wall (boards) around it with clear glass above. In the foreground on the ice lie a hockey stick and a black puck. No people.")
J["na_kan_kakh"]=(NT,["apple"],"A generic person drawn as a simple outline figure with NO face (blank head, no eyes, no nose, no mouth), wearing a knit hat and scarf and white ice skates, skating on a big ice hockey rink: smooth white ice with red and blue lines and the white boards of the rink behind. Full body visible, mid-glide.")
J["sivodnya"]=("Numbers are allowed, but no words or letters. ",["vchyera"],"")
J["zaftra"]=("Numbers are allowed, but no words or letters. ",["vchyera"],"")
P={}
P["sivodnya"]="Reference image 1 is the existing YESTERDAY picture. Redraw it EXACTLY the same: the same five tear-off calendar pages with the numbers 19, 20, 21, 22, 23, same sizes (growing toward the biggest page 22), same colours, same positions, same style. Only two changes: (1) REMOVE the curved red arrow completely; (2) draw a bold bright red circle outline around the biggest page 22 with a few small short emphasis lines around it. Nothing else changes."
P["zaftra"]="Reference image 1 is the existing YESTERDAY picture (five tear-off calendar pages, the biggest in the middle, a curved arrow going back to the previous page, the page after it faded gray). Draw the mirrored TOMORROW version in exactly the same style, colours and page design: five tear-off pages with numbers 21, 22, 23, 24, 25 from left to right. Page 21 is small and faded gray (the past). Page 22 (today) is the BIGGEST, in the middle. Pages 23, 24, 25 to its right are full colour and get progressively SMALLER (23 slightly smaller than 22, 25 the smallest). A curved red arrow below goes FORWARD (to the right) from page 22 to page 23."
WD=[("vaskrisyen_ye","FIRST","Sun","1, 8, 15, 22 and 29"),("panidyel_nik","SECOND","Mon","2, 9, 16, 23 and 30"),("ftornik","THIRD","Tue","3, 10, 17 and 24"),("srida","FOURTH","Wed","4, 11, 18 and 25"),("chitvyerk","FIFTH","Thu","5, 12, 19 and 26"),("pyatnitsa","SIXTH","Fri","6, 13, 20 and 27"),("subota","SEVENTH (last)","Sat","7, 14, 21 and 28")]
CAL=("Reference image 1 is the STYLE reference (colours, outlines, shading). A wall calendar page for one month, spiral binding on top, a red header band. Below the red band a header row of seven weekday abbreviations, exactly: Sun Mon Tue Wed Thu Fri Sat (each in its own column, spelled exactly like that, 3 letters each, Sun and Sat in red, the others dark brown). Below it a grid of 7 columns and 5 rows with the numbers: row 1: 1 2 3 4 5 6 7; row 2: 8 9 10 11 12 13 14; row 3: 15 16 17 18 19 20 21; row 4: 22 23 24 25 26 27 28; row 5: 29 30. The numbers in the first column (1, 8, 15, 22, 29) and in the last column (7, 14, 21, 28) are RED, all other numbers dark brown. No other words. ONE tall pill-shaped bright blue outline (a rounded rectangle) encloses the whole {N} column from the weekday abbreviation {A} down to the last number: the abbreviation {A} and the numbers {NUMS}, and no other column.")
for i,n,a,nums in WD:
    J[i]=("Letters and numbers are allowed only as described. ",["apple"],CAL.replace("{N}",n).replace("{A}",a).replace("{NUMS}",nums))
only=sys.argv[1:] 
ids=only or list(J)
for k in ids:
    if os.path.exists("raw/%s.png"%k): shutil.move("raw/%s.png"%k,"raw/old_%s.png"%k)
def job(k):
    t,r,s=J[k]
    if k in P: s=P[k]
    return gen(k,BASE.replace("{T}",t)+s if k not in P else t+s,["refs/%s.png"%x for x in r]) or 0
with ThreadPoolExecutor(3) as ex: c=list(ex.map(job,ids))
print("total",round(sum(c),3))
