import sys,json,pathlib
sys.path.insert(0,'studio/render')
import render as r
h=pathlib.Path('tmpvoice')
for i,t in enumerate(json.load(open(h/'lines.json',encoding='utf-8'))):
    u=r.tts_sarvam(t,h/f'v{i}.wav'); print(i,u)
    if not u: sys.exit('sarvam failed: '+r.SARVAM_NOTE)
