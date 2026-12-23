"""Local, line-addressable acting. No provider downloads or network requests."""
import hashlib
import json
import os
import tempfile
import wave
from pathlib import Path
from functools import lru_cache
from threading import Lock
import numpy as np
from .contract import RATE, require, wav_length
from .media import run

MODELS = Path("inputs/models")
FILES = ("kokoro-v1.0.onnx","voices-v1.0.bin")
LOCK=Lock()
# Small per-line rate changes preserve a character's identity.
DIRECTION = dict(angry=1.065, urgent=1.08, excited=1.05, annoyed=1.04, confused=.98,
    disbelief=.95, dry=1., deadpan=.95, whisper=.93, hesitant=.94, teasing=.99,
    relieved=1.02, pleased=1., neutral=1., sarcastic=.98, laughing=1.03, emphasis=.96)

def sha(path):
    h=hashlib.sha256()
    with open(path,'rb') as f:
        for buf in iter(lambda:f.read(1<<20),b''): h.update(buf)
    return h.hexdigest()

def digest(data):
    return hashlib.sha256(json.dumps(data,sort_keys=True,allow_nan=False).encode()).hexdigest()

@lru_cache
def engine():
    import onnxruntime as ort
    from kokoro_onnx import Kokoro
    opt=ort.SessionOptions()
    opt.intra_op_num_threads=min(3,os.cpu_count() or 1)
    opt.inter_op_num_threads=1
    session=ort.InferenceSession(str(MODELS/FILES[0]),opt,providers=['CPUExecutionProvider'])
    return Kokoro.from_session(session,str(MODELS/FILES[1]))

def identity(provider):
    if provider=='kokoro':
        from importlib.metadata import version
        return dict(provider=provider,version=version('kokoro-onnx'),
                    models={f:sha(MODELS/f) for f in FILES})
    require(provider=='flite','unknown provider')
    return dict(provider=provider,version=run('ffmpeg','-version').decode().splitlines()[0])

def synth(text,voice,speed,provider,tmp):
    if provider=='kokoro':
        audio,sr=engine().create(text,voice=voice,speed=speed,lang='en-us')
        raw=tmp/'take.f32'
        raw.write_bytes((audio/max(1.,float(np.max(abs(audio)))*1.3)).astype('<f4').tobytes())
        args=['-f','f32le','-ar',sr,'-i',raw]
    else:
        require(voice in ('slt','kal','awb','rms','kal16'),'unknown flite voice')
        src=tmp/'line.txt'
        src.write_text(text)
        args=['-f','lavfi','-i',f'flite=textfile={src}:voice={voice}','-af',f'atempo={speed}']
    pcm=run('ffmpeg','-v','error',*args,'-ar',RATE,'-ac',1,'-f','s16le','-')
    x=np.frombuffer(pcm,'<i2')
    voiced=np.flatnonzero(np.abs(x.astype(float))>90)
    require(voiced.size>480,'silent take')
    return x[max(0,voiced[0]-960):voiced[-1]+2200]

def prepare(slot,cache,story,model):
    cache.mkdir(parents=True,exist_ok=True)
    folder=slot/'voiceovers'
    folder.mkdir(exist_ok=True)
    takes=[]
    for i,row in enumerate(story['messages'],1):
        char=story['characters'][row['speaker']]
        mood=row['delivery']
        speed=round(char['speed']*DIRECTION[mood],3)
        text=row.get('spoken',row['text'])
        spec=dict(voice=char['voice'],text=text,speed=speed,delivery=mood)
        key=digest([spec,model,sha(__file__)])
        sound=cache/(key+'.wav')
        checksum=cache/(key+'.sha256')
        with LOCK:
            if not sound.exists() or not checksum.exists() or sha(sound)!=checksum.read_text():
                with tempfile.TemporaryDirectory() as d:
                    data=synth(text,char['voice'],speed,model['provider'],Path(d))
                    with wave.open(str(sound),'wb') as out:
                        out.setparams((1,2,RATE,0,'NONE',''))
                        out.writeframes(data.tobytes())
                    checksum.write_text(sha(sound))
            target=folder/f'{i:03}.wav'
            if not target.exists() or sha(target)!=checksum.read_text():
                target.write_bytes(sound.read_bytes())
            takes.append(dict(**spec,speaker=row['speaker'],samples=wav_length(target),
                              path=str(target.relative_to(slot)),sha256=sha(target)))
    return takes
