"""Offline regression tests for V3, the iSpoof adapter and project links."""
import json
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from PIL import Image
from shorts import contract as c, visual as ui
from shorts.__main__ import audit, game_for

ROOT = Path(__file__).resolve().parents[1]


class Conversation(unittest.TestCase):
    def setUp(self):
        self.rows = c.load(ROOT/"examples/renderer.json")
        self.meta = c.load(ROOT/"examples/metadata.json")
        self.cues = {"images":{"IMG_1":0,"IMG_2":1000,"IMG_3":34012},
                     "bleeps":{"19":[7000,9500]}}
        self.lengths = [65003]*len(self.rows)

    def test_worked_example(self):
        out = c.validate(self.rows)
        self.assertEqual(out["bubbles"],49)
        self.assertFalse(out["warnings"])
        self.assertEqual(len(c.describe(self.rows).splitlines()),49)
        self.assertEqual(len(c.keys(self.rows,self.meta)["rhymes"]),5)

    def test_reject_bad_events(self):
        for i,field,value in [(0,"speaker","BLUE"),(0,"image_id",None),(1,"clear_after",1),
                              (2,"sfx","POP"),(3,"page",6),(23,"text","this is too long"),
                              (-14,"text","almost"),(-3,"sfx",["IMESSAGE_POP"]),(-1,"clear_after",False)]:
            with self.subTest(index=i,field=field):
                rows=deepcopy(self.rows)
                rows[i][field]=value
                with self.assertRaises(ValueError):
                    c.validate(rows)

    def test_measured_cut(self):
        cut=c.timeline(self.rows,self.lengths,self.cues)
        events=cut["events"]
        self.assertEqual(events[0]["frame"],0)
        self.assertEqual(events[0]["image_end_frame"],events[5]["frame"])
        self.assertEqual(events[18]["sfx"]["BLEEP"],events[18]["voice_sample"]+7000)
        self.assertGreaterEqual(cut["frames"]-events[-1]["image_frame"],72)
        self.assertGreaterEqual(cut["frames"]*c.SPF-events[-1]["voice_sample"]-events[-1]["samples"],72*c.SPF)
        self.assertEqual(cut["music_frame"],events[-15]["frame"])
        for event,nxt in zip(events,events[1:]):
            gap=nxt["voice_sample"]-event["voice_sample"]-event["samples"]
            self.assertTrue(0 <= gap <= (2400 if event["page"] in (5,6) else 3840))
            self.assertEqual(event["frame"]*800,event["sfx"]["IMESSAGE_POP"])

    def test_resync(self):
        one=c.timeline(self.rows,self.lengths,self.cues)
        self.lengths[12]+=c.SPF*9
        two=c.timeline(self.rows,self.lengths,self.cues)
        self.assertEqual(one["events"][6],two["events"][6])
        self.assertEqual(one["frames"]+9,two["frames"])
        self.assertEqual(one["events"][-1]["image_frame"]+9,two["events"][-1]["image_frame"])

    def test_bad_clock(self):
        for lengths in ([100]*49,[99000]*49,self.lengths[:-1]):
            with self.assertRaises(ValueError):
                c.timeline(self.rows,lengths,self.cues)
        with self.assertRaisesRegex(ValueError,"bleep"):
            c.timeline(self.rows,self.lengths,dict(self.cues,bleeps={}))
        self.cues["images"]["IMG_3"]=99000
        with self.assertRaisesRegex(ValueError,"offset"):
            c.timeline(self.rows,self.lengths,self.cues)

    def test_late_hook(self):
        self.lengths[0]=166000
        self.cues["images"]["IMG_1"]=150000
        with self.assertRaisesRegex(ValueError,"hook"):
            c.timeline(self.rows,self.lengths,self.cues)

    def test_duplicate_history(self):
        a={"keys":c.keys(self.rows,self.meta)}
        c.compare([a])
        with self.assertRaisesRegex(ValueError,"repeated"):
            c.compare([a,deepcopy(a)])

    def test_source_intervals(self):
        a={"keys":{},"gameplay":["route",0,120]}
        c.compare([a,{"keys":{},"gameplay":["route",120,150]}])
        with self.assertRaisesRegex(ValueError,"overlapping"):
            c.compare([a,{"keys":{},"gameplay":["route",119,400]}])

    def test_clearance_before_decode(self):
        with TemporaryDirectory() as d:
            path=Path(d)
            c.save(path/"gameplay.json",{"path":"empty.mp4","source_id":"x","rights":""})
            with self.assertRaisesRegex(ValueError,"rights"):
                game_for(path,4000)

    def test_no_repeat_across_slots(self):
        with TemporaryDirectory() as d:
            path=Path(d)
            for name in c.SLOTS:
                slot=path/name
                slot.mkdir()
                c.save(slot/"metadata.json",self.meta)
                c.save(slot/"renderer.json",self.rows)
            with self.assertRaisesRegex(ValueError,"repeated"):
                audit(path)

    def test_ispoof_css_drives_frames(self):
        self.assertEqual(ui.CSS[".user-bubble"]["border-radius"],"18px 18px 4px 18px")
        self.assertEqual(ui.CSS[".contact-bubble"]["border-radius"],"18px 18px 18px 4px")
        for speaker,color in [("GRAY",(38,38,41)),("BLUE",(10,132,255))]:
            bubble=ui.bubble({"speaker":speaker,"text":"phone bill"},40)
            self.assertEqual(bubble.getpixel((bubble.width//2,8))[:3],color)
        with patch.dict(ui.CSS[".user-bubble"],background="#f0ab13"):
            im=ui.bubble({"speaker":"BLUE","text":"hello"},40)
            self.assertEqual(im.getpixel((im.width//2,9))[:3],(240,171,19))

    def test_geometry_all_pages(self):
        events=c.timeline(self.rows,self.lengths,self.cues)["events"]
        with TemporaryDirectory() as d:
            slot=Path(d)
            (slot/"assets").mkdir()
            for name in c.DROPS:
                Image.new("RGB",(920,524),"orange").save(slot/"assets"/(name+".png"))
            for page in range(1,10):
                rows=[r for r in self.rows if r["page"]==page]
                group=[e for e in events if e["page"]==page]
                items=ui.layout(slot,rows,group)
                previous=0
                self.assertEqual(sum(t[-1] for t in items), int(page==1))
                for frame,pic,x,y,blue,head in items:
                    self.assertTrue(0<=x and x+pic.width<=ui.WIDTH)
                    self.assertTrue(previous<=y and y+pic.height<=ui.HEIGHT)
                    previous=y+pic.height
                full=ui.panel(items,group[-1]["clear_frame"]-1)
                marked=ui.panel(items,group[-1]["clear_frame"]-1,test=True)
                self.assertEqual(full.tobytes(),marked.crop((0,0,ui.WIDTH,ui.HEIGHT)).tobytes())

    def test_no_overflow(self):
        with self.assertRaisesRegex(ValueError,"too wide"):
            ui.bubble({"speaker":"BLUE","text":"W"*200},40)

    def test_project_files(self):
        skills=sorted((ROOT/".agents/skills").glob("*/SKILL.md"))
        self.assertEqual(len(skills),10)
        for file in skills:
            body=c.read(file)
            self.assertIn("name: "+file.parent.name+"\n",body)
            self.assertIn("description: ",body)
            self.assertIn("$"+file.parent.name,c.read(file.parent/"agents/openai.yaml"))
        self.assertEqual(len(list((ROOT/"prompts").glob("[0-9][0-9]-*.md"))),10)
        self.assertIn("Apache License",c.read(ROOT/"ui/ispoof/LICENSE"))
        self.assertIn("I'M LOCKING IN.",c.read(ROOT/"SHORTS_FACTORY_V3.md"))


if __name__=="__main__":
    unittest.main()
