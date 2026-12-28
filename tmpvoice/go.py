import json,pathlib,os,base64,subprocess,urllib.request
h=pathlib.Path('tmpvoice')
for n,t in json.load(open(h/'lines.json')):
    b=dict(text=t,target_language_code='en-IN',speaker='shubh',model='bulbul:v3',pace=1.0,temperature=.6)
    r=urllib.request.Request('https://api.sarvam.ai/text-to-speech',data=json.dumps(b).encode(),headers={'api-subscription-key':os.environ['SARVAM_API_KEY'].strip(),'Content-Type':'application/json'})
    f=h/f'r{n}.wav';f.write_bytes(base64.b64decode(json.load(urllib.request.urlopen(r,timeout=90))['audios'][0]));subprocess.run(['ffmpeg','-y','-loglevel','error','-i',f,'-af','silenceremove=start_periods=1:start_threshold=-48dB,areverse,silenceremove=start_periods=1:start_threshold=-48dB,areverse','-ar','44100','-ac','1',h/f'{n}.wav'],check=True);f.unlink()
