import json,os,sys,time,urllib.request,uuid
KEY="OPENAI_KEY_REMOVED"
def whisper(path,words=True):
    b=uuid.uuid4().hex; data=open(path,'rb').read()
    def part(n,v): return f'--{b}\r\nContent-Disposition: form-data; name="{n}"\r\n\r\n{v}\r\n'.encode()
    body=part('model','whisper-1')+part('language','ru')+part('response_format','verbose_json')
    if words: body+=part('timestamp_granularities[]','word')
    body+=f'--{b}\r\nContent-Disposition: form-data; name="file"; filename="a.mp3"\r\nContent-Type: audio/mpeg\r\n\r\n'.encode()+data+f'\r\n--{b}--\r\n'.encode()
    req=urllib.request.Request('https://api.openai.com/v1/audio/transcriptions',data=body,headers={'Authorization':'Bearer '+KEY,'Content-Type':'multipart/form-data; boundary='+b})
    for i in range(3):
        try: return json.load(urllib.request.urlopen(req,timeout=60))
        except Exception as e: err=str(e).replace(KEY,'***'); time.sleep(2)
    return {'error':err}
if __name__=='__main__':
    import glob
    base='/home/claude/app/drafts/ru-units-21-30/'
    d=json.load(open(base+'gen-log-ws.json'))
    flags={os.path.basename(f)[:-5] for f in glob.glob('/mnt/user-data/outputs/flags/wsflags/*.json')}
    doubled=[l.split('|')[0] for l in open('/home/claude/fix/doubled.txt').read().split()]
    out={}
    for x in d:
        fid=('w_' if x['kind']=='word' else 's_')+x['key']
        if x['role']=='teacher_slow' and fid in doubled:
            r=whisper(base+'ws-audio/'+os.path.basename(x['file']))
            out[fid]={'text':r.get('text'),'words':r.get('words'),'dur':r.get('duration'),'err':r.get('error')}
            json.dump(out,open('/home/claude/fix/whisper_full.json','w'),ensure_ascii=False)
    print('done',len(out))
