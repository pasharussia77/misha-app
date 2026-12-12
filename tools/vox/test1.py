import sys; sys.path.insert(0,'/home/claude/vox')
from lib import *
os.makedirs("aud",exist_ok=True)
T=[("tikhon","Бабушка, я голодный!","Так."),("babushka","Хорошо, идите кушать!","Бабушка, я голодный!"),("dedushka","Вот блинчики и сметана. Хочешь, Ева?","Так."),("sasha","Да! И чёрный хлеб очень вкусный!","Суп очень вкусный! Спасибо, бабушка!"),
 ("yeva_mila","Блинчики! Да, хочу! Спасибо, дедушка!","Вот блинчики и сметана. Хочешь, Ева?"),("yeva_ivanna","Блинчики! Да, хочу! Спасибо, дедушка!","Вот блинчики и сметана. Хочешь, Ева?"),("yeva_nataly","Блинчики! Да, хочу! Спасибо, дедушка!","Вот блинчики и сметана. Хочешь, Ева?")]
for role,t,prev in T:
    try:
        b,rid=tts(role,t,seed_of(role,t),prev); out=f"aud/test_{role}.mp3"; fl=process(b,role,out)
        print(role,"ok",round(dur(out),2),"s",fl,"|",whisper(out),"|",rid)
    except Exception as e: print(role,"ERR",e)
