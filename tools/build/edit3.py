m=open('xm_module.js',encoding='utf-8').read()
def sub(a,b,n=1):
    global m
    assert m.count(a)==n,(m.count(a),a[:80]); m=m.replace(a,b)
sub('''    xw("molodets", "молоде'ц",''','''    xw("vkusny", "вку'сный", "yummy (masc.)", "fkoosny", ""),
    xw("vkusnaya", "вку'сная", "yummy (fem.)", "fkoosnaya", ""),
    xw("molodets", "молоде'ц",''')
sub('''groups:[["xm_kasha","xm_borsch","xm_golubtsy","xm_sup","xm_chyorny_hleb","xm_blinchiki"], ["xm_smetana","xm_golodny","xm_golodnaya","xm_molodets","xm_umnitsa"]]''','''groups:[["xm_kasha","xm_borsch","xm_golubtsy","xm_sup","xm_chyorny_hleb","xm_blinchiki","xm_smetana"], ["xm_golodny","xm_golodnaya","xm_vkusny","xm_vkusnaya","xm_molodets","xm_umnitsa"]]''')
sub('''    xs("Иди'те ку'шать!", "Come eat!", 0, "C"),''','''    xs("Иди'те ку'шать!", "Come eat!", 0, "C"),
    xs("Хорошо', иди'те ку'шать!", "OK, come eat!", 0, "C"),
    xs("Уже' иду'!", "I’m coming!", 0, "C"),
    xs("Борщ о'чень вку'сный.", "The borscht is so yummy.", 0, "G"),
    xs("Ка'ша о'чень вку'сная.", "The kasha is so yummy.", 0, "G"),''')
sub('''    xs("Я помо'ю посу'ду.", "I’ll wash the dishes.", 1, "G"),
    xs("Я подмету'.", "I’ll sweep.", 1, "G"),
    xs("Я уберу' со стола'.", "I’ll clear the table.", 1, "G"),''','''    xs("Я уберу' со стола'.", "I’ll clear the table.", 1, "G"),
    xs("Я помо'ю посу'ду.", "I’ll wash the dishes.", 1, "G"),
    xs("Я подмету'.", "I’ll sweep.", 1, "G"),''')
sub('''"стола'","ба'бушка","де'душка"].map(R)''','''"стола'","ба'бушка","де'душка","молоде'ц","у'мница","голубцы'","вку'сный","вку'сная"].map(R)''')
sub('''    [ xl("babushka","Иди'те ку'шать!","Come eat!"),
      xl("tikhon","Ба'бушка, я хочу' ку'шать!","Grandma, I want to eat!"),
      xl("babushka","Вот ка'ша. Хо'чешь?"''','''    [ xl("tikhon","Ба'бушка, я голо'дный!","Grandma, I’m hungry!"),
      xl("babushka","Хорошо', иди'те ку'шать!","OK, come eat!"),
      xl("tikhon","Уже' иду'!","I’m coming!"),
      xl("babushka","Вот ка'ша. Хо'чешь?"''')
sub('''xl("tikhon","Ка'ша… О'чень вку'сно!","Kasha… It’s so yummy!")''','''xl("tikhon","Ка'ша о'чень вку'сная!","The kasha is so yummy!")''')
sub('''xl("babushka","Вот суп. И вот чёрный хлеб.","Here’s soup. And here’s dark rye bread."),''','''xl("babushka","Хорошо', вот суп. И вот чёрный хлеб.","OK, here’s soup. And here’s dark rye bread."),''')
sub('''xl("yeva","Суп… О'чень вку'сно! Спаси'бо, ба'бушка!","Soup… It’s so yummy! Thank you, Grandma!")''','''xl("yeva","Суп о'чень вку'сный! Спаси'бо, ба'бушка!","The soup is so yummy! Thank you, Grandma!")''')
sub('''xl("sasha","Да! И чёрный хлеб о'чень вку'сно!","Yes! And the dark rye bread is so yummy too!")''','''xl("sasha","Да! И чёрный хлеб о'чень вку'сный!","Yes! And the dark rye bread is so yummy too!")''')
a=m.index('''    [ xl("tikhon","Я нае'лся!","I’m full!"),'''); b=m.index('''      xl("dedushka","А я подмету'!"''')
m=m[:a]+'''    [ xl("tikhon","Я нае'лся!","I’m full!"),
      xl("yeva","И я наела'сь! О'чень вку'сно, ба'бушка!","I’m full too! It was so yummy, Grandma!"),
      xl("sasha","Спаси'бо, ба'бушка!","Thank you, Grandma!"),
      xl("yeva","А я уберу' со стола'.","And I’ll clear the table."),
      xq("Who will clear the table?", ["Sasha","Yeva","Tikhon"], 1),
      xl("sasha","А я помо'ю посу'ду.","And I’ll wash the dishes."),
      xq("Who will wash the dishes?", ["Sasha","Yeva","Tikhon"], 0),
'''+m[b:]
a=m.index('  chat:[["l",R("Иди\'те ку\'шать!")'); b=m.index('\n',a)
m=m[:a]+'''  chat:[["l",R("Ба'бушка, я голо'дный!"),"Grandma, I’m hungry!"],["r",R("Хорошо', иди'те ку'шать!"),"OK, come eat!"],["l",R("Уже' иду'!"),"I’m coming!"],["r",R("Хо'чешь голубцы'?"),"Want some stuffed cabbage rolls?"],["l",R("Да, хочу'! О'чень вку'сно!"),"Yes, I do! It’s so yummy!"],["r",R("Отли'чно!"),"Great!"]],'''+m[b:]
sub('''"«Молоде'ц» (well done)''','''"«Вку'сный» goes with boy words (борщ, суп), «вку'сная» with girl words (ка'ша). «О'чень вку'сно!» works for anything.","«Молоде'ц» (well done)''')
m=m.rstrip()+"\n"+open('rehearsal.js',encoding='utf-8').read()
open('xm_module.js','w',encoding='utf-8').write(m)
