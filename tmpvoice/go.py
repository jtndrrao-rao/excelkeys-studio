import sys,json,pathlib,os
sys.path.insert(0,'studio/render')
import render as r
h=pathlib.Path('tmpvoice');C={'chabi':['shubh'],'boss':['ratan','ashutosh','kabir','aditya'],'aman':['aayan','varun','rohan','rahul']}
used={}
for i,(w,t) in enumerate(json.load(open(h/'lines.json',encoding='utf-8'))):
    for s in ([used[w]] if w in used else C[w]):
        os.environ['SARVAM_SPEAKER']=s;os.environ['SARVAM_MODEL']='bulbul:v3';u=r.tts_sarvam(t,h/f'v{i}.wav')
        if u and u.startswith('sarvam:bulbul:v3'):used[w]=s;break
    print(i,w,u)
    if not u: sys.exit(r.SARVAM_NOTE)
open(h/'used.json','w').write(json.dumps(used))
