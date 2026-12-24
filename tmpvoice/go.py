import json,pathlib,os,base64,subprocess,urllib.request
h=pathlib.Path('tmpvoice')
for i,t in enumerate(json.load(open(h/'lines.json',encoding='utf-8'))):
    b=dict(text=t,target_language_code='hi-IN',speaker='shubh',model='bulbul:v3',pace=1.06,temperature=.75)
    r=urllib.request.Request('https://api.sarvam.ai/text-to-speech',data=json.dumps(b).encode(),headers={'api-subscription-key':os.environ['SARVAM_API_KEY'].strip(),'Content-Type':'application/json'})
    f=h/f'r{i}.wav';f.write_bytes(base64.b64decode(json.load(urllib.request.urlopen(r,timeout=90))['audios'][0]));subprocess.run(['ffmpeg','-y','-loglevel','error','-i',f,'-ar','44100','-ac','1',h/f'v{i}.wav'],check=True);f.unlink()
