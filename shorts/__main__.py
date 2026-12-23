"""Run with python3 -m shorts from the repository root."""
import argparse
import json
import shutil
import subprocess
import sys
import tempfile
import wave
from importlib.util import find_spec
from pathlib import Path

from .contract import (SLOTS, SPF, FPS, load, save, plan, validate, require, keys,
                       compare, timeline, wav_length)

ROOT = Path(__file__).resolve().parents[1]


def doctor():
    import platform
    tools = {name:bool(shutil.which(name)) for name in ("ffmpeg","ffprobe")}
    tools.update({name:bool(find_spec(name)) for name in ("PIL","numpy")})
    tools["python 3.10+"] = sys.version_info >= (3,10)
    if tools["ffmpeg"]:
        for kind,marker in [("-encoders","libx264"),("-encoders","aac"),("-filters","loudnorm")]:
            info = subprocess.check_output(["ffmpeg","-hide_banner",kind],text=True)
            tools[marker] = marker in info
    if tools["PIL"]:
        from .visual import font
        font(40)
    devices={"cpus":__import__("os").cpu_count(),"free_mib":shutil.disk_usage(ROOT).free//2**20,
             "nvidia":Path("/dev/nvidia0").exists(),"dri":Path("/dev/dri").exists(),
             "kokoro":bool(find_spec("kokoro_onnx")) and all((ROOT/"inputs/models"/f).is_file()
                 for f in ["kokoro-v1.0.onnx","voices-v1.0.bin"])}
    return {"resources":devices,"python":platform.python_version(),"tools":tools,"ready":all(tools.values()),
            "skills":len(list((ROOT/".agents/skills").glob("*/SKILL.md"))),
            "note":"Local tools only. Check authorized voices, gameplay and music separately."}


def game_for(slot, count):
    from .media import probe
    data = load(slot/"gameplay.json")
    path = (slot/data["path"]).resolve()
    require(data["source_id"].strip() and data["rights"].strip() and
            data["native_60_verified"] is True and data["hud_free"] is True,
            "record source, rights, native 60 and clean frame review")
    video,audio,duration = probe(path)
    from fractions import Fraction
    require(Fraction(video["avg_frame_rate"]) == FPS and Fraction(video["r_frame_rate"]) == FPS,
            "source must be native 60 fps")
    start = data["start_frame"]
    require(type(start) is int and start >= 0 and duration*FPS+.01 >= start+count,
            "insufficient gameplay for the requested interval")
    require(data.get("use_audio",True) in (True,False), "gameplay audio setting")
    return path,start,bool(audio and data.get("use_audio",True)),data["source_id"]


def audit(batch):
    history = batch.parent/"production_history.json"
    previous = load(history) if history.exists() else []
    entries, missing = [], []
    for name in SLOTS:
        slot = batch/name
        rows, meta = load(slot/"renderer.json"),load(slot/"metadata.json")
        validate(rows)
        title = meta["title"]
        require(title == title.lower() and title.endswith("💀") and
                1 <= len(title[:-1].split()) <= 6,"use short lowercase titles ending in 💀")
        tags = meta["hashtags"]
        require(isinstance(tags,list) and len(set(tags))==len(tags)==5 and
                all(t.startswith("#") and len(t)>1 and len(t.split())==1 for t in tags),
                "provide five different hashtags")
        entry = {"id":batch.name+"/"+name,"keys":keys(rows,meta)}
        if (slot/"timeline.json").exists() and (slot/"gameplay.json").exists():
            count = load(slot/"timeline.json")["frames"]
            _,start,_,source = game_for(slot,count)
            entry["gameplay"] = [source,start,start+count]
        else:
            missing.append(name)
        entries.append(entry)
    ids = {entry["id"] for entry in entries}
    older = [entry for entry in previous if entry["id"] not in ids]
    compare(older+entries)
    save(batch/"history_candidates.json",entries)
    return {"checked_prior_slots":len(older),"gameplay_pending":missing,"slots":len(entries)}


def inputs_hash(slot,cut):
    from .speech import digest,sha
    files=[slot/name for name in ("renderer.json","cues.json","gameplay.json","assets/music.wav")]
    files += [slot/e["voice"] for e in cut["events"]]
    files += [slot/e["image"] for e in cut["events"] if "image" in e]
    files += list((slot/"assets").glob("*POP.wav"))+list((slot/"assets").glob("*BOOM.wav"))
    files += [slot/load(slot/"gameplay.json")["path"],ROOT/"ui/ispoof/chat.css"]
    return digest(sorted((str(p.resolve().relative_to(slot.resolve())) if p.resolve().is_relative_to(slot.resolve()) else p.name,sha(p)) for p in files))


def render(slot):
    from .media import mix, encode, inspect
    require(not (slot/"final_video.mp4").exists(),"protect the verified export, work in a new slot")
    rows,cut = plan(slot)
    game,start,audio,source = game_for(slot,cut["frames"])
    cut.update(gameplay={"source_id":source,"start_frame":start,
                         "end_frame":start+cut["frames"],"use_audio":audio},
               music="assets/music.wav")
    cut["inputs_hash"]=inputs_hash(slot,cut)
    save(slot/"timeline.json",cut)
    with tempfile.TemporaryDirectory(dir=slot) as temp:
        out = Path(temp)/"candidate.mp4"
        bed = Path(temp)/"mix.wav"
        mix(slot,cut,game,start/FPS,audio,bed)
        encode(slot,rows,cut,game,start,bed,out)
        report = inspect(out,cut["frames"])
        out.replace(slot/"review.mp4")
    save(slot/"technical.json",report)
    return report


def qc(slot):
    from .media import inspect
    rows = load(slot/"renderer.json")
    cut = load(slot/"timeline.json")
    fresh = timeline(rows,[wav_length(slot/f"voiceovers/{n:03}.wav")
                          for n in range(1,len(rows)+1)],load(slot/"cues.json"))
    require(all(cut[k]==v for k,v in fresh.items()), "stale timing data, re-render")
    if "inputs_hash" in cut:
        require(cut["inputs_hash"]==inputs_hash(slot,cut),"changed media, re-render")
    path = slot/"review.mp4"
    if not path.exists():
        path = slot/"final_video.mp4"
    data = inspect(path, cut["frames"])
    save(slot/"technical.json",data)
    return data


def demo():
    """Render a short non-production fixture using the actual overlay and mix."""
    from .media import run, mix, encode, inspect, sine
    import numpy as np
    build = ROOT/"build"
    build.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(dir=build) as tmp:
        slot = Path(tmp)
        (slot/"assets").mkdir()
        (slot/"voiceovers").mkdir()
        game = slot/"chart.mp4"
        run("ffmpeg","-nostdin","-v","error","-f","lavfi","-i",
            "testsrc2=size=360x640:rate=60:duration=4","-pix_fmt","yuv420p",game)
        rows = [{"page":2,"speaker":s,"text":t} for s,t in [
            ("GRAY","You charged me for the stairs?"),("BLUE","Just the way up."),
            ("BLUE","Gravity covers the return trip.")]]
        def tone(path, hz, seconds):
            with wave.open(str(path),"wb") as w:
                w.setparams((1,2,48000,0,"NONE",""))
                w.writeframes((sine(hz,seconds)*2000).astype(np.int16).tobytes())
        tone(slot/"assets/music.wav",95,4)
        cut = {"events":[],"frames":240,"music_frame":120}
        for n,at in enumerate((0,74,138),1):
            voice = f"voiceovers/{n:03}.wav"
            tone(slot/voice,280+50*n,.9)
            cut["events"].append(dict(frame=at,voice_sample=at*SPF,samples=43200,
                                      voice=voice,clear_frame=240,sfx={"IMESSAGE_POP":at*SPF}))
        bed,out = slot/"mix.wav",slot/"test.mp4"
        mix(slot,cut,game,0,False,bed)
        encode(slot,rows,cut,game,0,bed,out,test=True)
        data = inspect(out,240,test=True)
        out.replace(build/"layout-test.mp4")
        return data


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command",required=True)
    for cmd in ("doctor","demo","lint","plan","audit","render","qc"):
        p = sub.add_parser(cmd)
        if cmd not in ("doctor","demo"):
            p.add_argument("path", type=Path, metavar={"lint":"RENDERER_OR_SLOT","audit":"BATCH"}.get(cmd,"SLOT"))
    if len(sys.argv) > 1 and sys.argv[1] not in ("doctor","demo","lint","plan","audit","render","qc"):
        from .factory import register, produce
        register(sub)
    a = parser.parse_args()
    if a.command in ("batch","resume","repair","analytics"):
        result = produce(a)
    elif a.command == "lint":
        result = validate(load(a.path/"renderer.json" if a.path.is_dir() else a.path))
    elif a.command == "plan":
        _,cut = plan(a.path)
        result = {"frames":cut["frames"], "seconds":cut["frames"]/FPS}
    elif a.command in ("doctor","demo"):
        result = (doctor if a.command == "doctor" else demo)()
    else:
        result = {"audit":audit,"render":render,"qc":qc}[a.command](a.path)
    print(json.dumps(result,indent=2))
    if result.get("complete",result.get("ready")) is False or result.get("mix_in_range") is False:
        return 1
    return 0


if __name__=="__main__":
    try:
        sys.exit(main())
    except (ValueError, OSError, ImportError, TypeError, IndexError, KeyError, RuntimeError, wave.Error,
            StopIteration, subprocess.CalledProcessError) as exc:
        sys.exit(f"Check inputs: {exc}")
