import json,pathlib,os,base64,subprocess,urllib.request,urllib.error,sys
h=pathlib.Path('tmpvoice');V={'chabi':('shubh',1.12),'boss':('ratan',1.08),'aman':('aayan',1.1)}
def tts(t,s,p,extra):
    b=dict(text=t,target_language_code='hi-IN',speaker=s,model='bulbul:v3',pace=p,**extra)
    r=urllib.request.Request('https://api.sarvam.ai/text-to-speech',data=json.dumps(b).encode(),headers={'api-subscription-key':os.environ['SARVAM_API_KEY'].strip(),'Content-Type':'application/json'})
    return base64.b64decode(json.load(urllib.request.urlopen(r,timeout=90))['audios'][0])
for i,(w,t) in enumerate(json.load(open(h/'lines.json',encoding='utf-8'))):
    s,p=V[w]
    for take in range(2 if w!='chabi' else 1):
        try:a=tts(t,s,p,{'temperature':1.0 if w!='chabi' else 0.7})
        except urllib.error.HTTPError as e:
            print(e.code,e.read()[:200]);a=tts(t,s,p,{})
        f=h/f'r{i}.wav';f.write_bytes(a);subprocess.run(['ffmpeg','-y','-loglevel','error','-i',f,'-ar','44100','-ac','1',h/f'v{i}{"b" if take else ""}.wav'],check=True);f.unlink()
