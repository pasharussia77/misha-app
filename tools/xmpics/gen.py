import sys,os,json,base64,urllib.request
KEY=os.environ['OAI']
STYLE=("Style: warm cozy storybook gouache painting with soft painted shading and visible gentle brush texture, NO dark outlines "
"(edges defined by color and soft shadow only), rich festive palette of deep pine green, cranberry red, warm gold and cream, "
"a soft glow of candlelight, tiny golden sparkles, rounded friendly shapes. Square composition, the single subject large and centered, "
"on a soft cream-and-pale-mint vignette background with a few faint snowflakes. Absolutely no text, letters or numbers.")
SUBJ={
 "borsch":"a steaming bowl of Russian red borscht (beet soup) with a spoonful of white sour cream on top and a green dill sprig, in a simple cream ceramic bowl",
 "konfety":"a small pile of colorful wrapped candies (red, gold, green twist wrappers) with one candy in front",
 "kasha":"a bowl of creamy oatmeal porridge (kasha) with a little pat of butter melting on top, in a cream ceramic bowl with a spoon",
 "sup":"a bowl of golden chicken noodle soup with carrot slices and a green parsley sprig, steam rising, in a cream ceramic bowl",
 "chyorny_hleb":"two slices of dark brown rye bread on a small wooden board, with a few caraway seeds",
 "blinchiki":"a small stack of thin golden Russian pancakes (blinchiki), one rolled, on a cream plate",
 "smetana":"a small white jar of sour cream with a wooden spoon lifting a dollop, with a little green dill",
 "rozhdestvo":"a cozy Christmas nativity scene: a small wooden stable with the baby Jesus in a manger on straw, Mary and Joseph kneeling beside it with simple soft faces and gentle halos, a bright golden star above, and behind them a large decorated Christmas tree with warm string lights and red and gold ornaments",
 "golubtsy":"a plate of three Russian stuffed cabbage rolls (golubtsy) in a light tomato sauce, with a dollop of white sour cream and a green dill sprig, on a cream plate",
 "novy_god":"New Year fireworks: golden and red sparkling fireworks bursting in a dark blue night sky over tiny snowy rooftops",
 "podarok":"one wrapped Christmas present: a red gift box with a gold ribbon and big bow",
 "podarki":"a pile of three wrapped Christmas presents of different sizes (red, green, gold) with ribbons",
}
for k in sys.argv[1:]:
    out=f"raw/{k}.png"
    if os.path.exists(out): continue
    body=json.dumps({"model":"gpt-image-2","prompt":SUBJ[k]+". "+STYLE,"size":"1024x1024","quality":"low","n":1}).encode()
    rq=urllib.request.Request("https://api.openai.com/v1/images/generations",data=body,headers={"Authorization":"Bearer "+KEY,"Content-Type":"application/json"})
    try:
        d=json.load(urllib.request.urlopen(rq,timeout=180))
        open(out,"wb").write(base64.b64decode(d["data"][0]["b64_json"])); print("ok",k)
    except Exception as e:
        print("ERR",k,getattr(e,'read',lambda:b'')()[:300] if hasattr(e,'read') else e)
