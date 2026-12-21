"""Optional integration check. Never places test media in a production slot."""
from pathlib import Path
import sys
import tempfile
import wave

import numpy as np
from PIL import Image,ImageDraw,ImageFont

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from shorts.contract import RATE, SPF, DROPS, load, plan, save
from shorts.media import run, sine, mix, encode, inspect


def tone(path,hz,n):
    with wave.open(str(path),"wb") as f:
        f.setparams((1,2,RATE,0,"NONE",""))
        f.writeframes((sine(hz,n/RATE)*2000).astype("<i2").tobytes())


def main():
    build=ROOT/"build"
    build.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(dir=build) as tmp:
        slot=Path(tmp)
        (slot/"assets").mkdir()
        (slot/"voiceovers").mkdir()
        rows=load(ROOT/"examples/renderer.json")
        save(slot/"renderer.json",rows)
        for name, color in zip(DROPS,("#ffca52","#50d5c8","#d6b6ff")):
            card=Image.new("RGB",(900,520),color)
            ImageDraw.Draw(card).text((450,260),name+" TEST",anchor="mm",fill="#171820",
                                      font=ImageFont.truetype("DejaVuSans.ttf",100))
            card.save(slot/f"assets/{name}.png")
        offsets={"images":{"IMG_1":RATE//3,"IMG_2":RATE//2,"IMG_3":RATE},"bleeps":{}}
        for n,row in enumerate(rows,1):
            if "BLEEP" in row["sfx"]:
                offsets["bleeps"][str(n)]=[6000,14000]
            hz = 330 if row["speaker"]=="GRAY" else 550
            tone(slot/f"voiceovers/{n:03}.wav",hz,SPF*(42 if row["page"] in (5,6) else 98))
        save(slot/"cues.json",offsets)
        tone(slot/"assets/music.wav",90,32*RATE)
        rows,cut=plan(slot)
        game=slot/"chart.mp4"
        run("ffmpeg","-nostdin","-v","error","-f","lavfi","-i",
            "smptebars=size=360x640:rate=60:duration=80","-pix_fmt","yuv420p",game)
        mix(slot,cut,game,0,False,slot/"mix.wav")
        target=slot/"test.mp4"
        encode(slot,rows,cut,game,0,slot/"mix.wav",target,test=True)
        data=inspect(target,cut["frames"],test=True)
        assert data["mix_in_range"] and 60<=data["duration"]<=90, data
        target.replace(build/"nine-pages-test.mp4")
        print(data)


if __name__=="__main__":
    main()
