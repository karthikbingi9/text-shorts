"""Local media operations. FFmpeg receives argv only, never a shell program."""
import json
import math
import subprocess
import wave
from fractions import Fraction
from pathlib import Path

import numpy as np
from .contract import FPS, RATE, SPF, require


def run(*cmd):
    return subprocess.check_output(list(map(str,cmd)),stdin=subprocess.DEVNULL)


def probe(path):
    raw = json.loads(run("ffprobe","-v","error","-show_streams","-show_format","-of","json",path))
    video = next(s for s in raw["streams"] if s["codec_type"] == "video")
    audio = next((s for s in raw["streams"] if s["codec_type"] == "audio"),None)
    return video,audio,float(video.get("duration",raw["format"]["duration"]))


def measure(path):
    result = subprocess.run(["ffmpeg","-nostdin","-hide_banner","-nostats","-v","info","-xerror",
                             "-i",str(path),"-map","0:a:0","-af",
                             "loudnorm=I=-14:TP=-1.5:LRA=7:print_format=json","-f","null","-"],
                            stderr=subprocess.PIPE,text=True,check=True)
    stats, _ = json.JSONDecoder().raw_decode(result.stderr[result.stderr.rindex("{"):])
    return float(stats["input_i"]),float(stats["input_tp"])


def inspect(path, count, test=False, fps=FPS, limits=(60,90)):
    require(fps in (30,60), 'unsupported fps')
    video,audio,duration = probe(path)
    require((video["codec_name"],video["width"],video["height"],video["pix_fmt"]) ==
            ("h264",1080,1920,"yuv420p"), "video stream format")
    require(audio and (audio["codec_name"],audio["sample_rate"],audio["channels"]) ==
            ("aac","48000",2), "audio stream format")
    require(abs(float(audio["duration"]) - duration) < .05, "audio end drift")
    require(abs(duration-count/fps) <= 1/fps and (test or limits[0] <= duration <= limits[1]), "runtime")
    require(Fraction(video["avg_frame_rate"]) == fps, "average frame rate")
    pts = run("ffprobe","-v","error","-select_streams","v:0","-show_entries",
              "frame=best_effort_timestamp_time","-of","json",path)
    frames = json.loads(pts)["frames"]
    require(len(frames)==count and all(abs(float(f["best_effort_timestamp_time"])-i/fps)<.0001
                                       for i,f in enumerate(frames)), "missing frame or irregular cadence")
    run("ffmpeg","-nostdin","-v","error","-xerror","-i",path,"-f","null","-")
    level,peak = measure(path)
    require(math.isfinite(level) and math.isfinite(peak),"silent or invalid mix")
    return {"duration":duration,"frames":count,"lufs":level,"true_peak_dbtp":peak,
            "mix_in_range":-15 <= level <= -13 and peak <= -1,
            "status":"TEST" if test else "REVIEW"}


def samples(path, offset=0, duration=None):
    trim = ["-t",str(duration)] if duration else []
    data = run("ffmpeg","-v","error","-nostdin","-ss",str(offset),"-i",path,*trim,
               "-vn","-ac","1","-ar",RATE,"-f","f32le","-")
    return np.frombuffer(data,dtype="<f4").copy()


def sine(freq,seconds):
    t = np.arange(round(seconds*RATE))/RATE
    return np.sin(2*np.pi*freq*t)


def level(signal,db):
    rms = float(np.sqrt(np.mean(signal**2))) if len(signal) else 0
    require(math.isfinite(rms) and rms > .00001,"empty or silent audio")
    return signal * (10**(db/20) / rms)


def mix(slot,cut,game,offset,has_audio,out):
    length = cut["frames"]*SPF
    track = np.zeros(length,dtype=np.float32)
    def put(pos,clip):
        end = min(pos+len(clip), length)
        track[pos:end] += clip[:end-pos]
    effects = {}
    for name,freq,duration in [("IMESSAGE_POP",840,.07),("IMAGE_POP",530,.13),("VINE_BOOM",58,.43)]:
        path = slot/"assets"/(name+".wav")
        if path.exists():
            effects[name] = level(samples(path, duration=duration),-32 if freq>100 else -26)
        else:
            # Original synthesized accents. The cue names describe editing roles.
            t = np.arange(int(RATE*duration))/RATE
            sweep = freq*(t+.12*duration*(1-np.exp(-t*16/duration)))
            effects[name] = (.10 if freq>100 else .21)*np.sin(2*np.pi*sweep)*np.exp(-6*t/duration)
    for e in cut["events"]:
        with wave.open(str(slot/e["voice"]),"rb") as f:
            speech = np.frombuffer(f.readframes(e["samples"]),"<i2").astype(np.float32)/32768
        speech = level(speech,-17)
        start = e["voice_sample"]
        for name,at in e["sfx"].items():
            if name=="BLEEP":
                a,b = at-start,e["bleep_end_sample"]-start
                speech[a:b] = sine(960,(b-a)/RATE)*.15
            else:
                put(at,effects[name])
        put(start,speech)
    if has_audio:
        ambience = samples(game,offset,length/RATE)
        if len(ambience) and np.max(np.abs(ambience))>.0001:
            put(0,level(ambience,-41))
    music_start = cut["music_frame"]*SPF
    music = samples(slot/"assets/music.wav",duration=(length-music_start)/RATE)
    require(len(music)>=length-music_start-1, "music too short for the finale")
    put(music_start,level(music,-34))
    track[-240:] *= np.linspace(1,0,240)
    with wave.open(str(out),"wb") as f:
        f.setparams((2,2,RATE,0,"NONE",""))
        f.writeframes(np.repeat(track*(30000/max(1,float(np.max(np.abs(track))))),2).astype("<i2").tobytes())


def encode(slot,rows,cut,game,start_frame,mix_file,target,test=False):
    from .visual import stream
    cmd = ["ffmpeg","-nostdin","-v","error","-xerror","-n","-ss",str(start_frame/FPS),
           "-i",str(game),"-f","image2pipe","-framerate","60","-vcodec","png","-i","pipe:0",
           "-i",str(mix_file),"-filter_complex",
           "[0:v]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,setsar=1,"
           "setpts=PTS-STARTPTS[bg];[bg][1:v]overlay=97:230:shortest=1:format=auto,format=yuv420p[v]",
           "-map","[v]","-map","2:a","-t",str(cut["frames"]/FPS),"-c:v","libx264","-crf","18",
           "-preset","veryfast","-threads","4","-r","60","-fps_mode","cfr","-pix_fmt","yuv420p",
           "-af","loudnorm=I=-14:TP=-1.5:LRA=7","-c:a","aac","-b:a","192k","-ar","48000","-ac","2",
           "-movflags","+faststart",str(target)]
    with subprocess.Popen(cmd,stdin=subprocess.PIPE) as process:
        try:
            stream(slot,rows,cut,process.stdin,test=test)
        finally:
            process.stdin.close()
        if process.wait():
            raise RuntimeError("FFmpeg failed to render")
