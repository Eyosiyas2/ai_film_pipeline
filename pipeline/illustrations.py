"""Render consistent, seeded picture-book illustrations from the shot plan."""
from __future__ import annotations

from pathlib import Path
import random
from PIL import Image, ImageDraw

import config
from pipeline.common import read_json, sha256_text, write_json


def render_scene(shot_id: int, seed: int) -> Image.Image:
    rng = random.Random(seed)
    w, h = 1280, 720
    im = Image.new("RGB", (w, h))
    d = ImageDraw.Draw(im)
    for y in range(h):
        t = min(1, y / 510)
        d.line((0, y, w, y), fill=(int(137 + 110*t), int(176 + 42*t), int(155 + 17*t)))
    sun = (1020, 165) if shot_id > 7 else (255, 170)
    d.ellipse((sun[0]-49, sun[1]-49, sun[0]+49, sun[1]+49), fill="#ffdda0")
    for x, y in [(90, 118), (470, 150), (805, 104), (1150, 195)]:
        d.arc((x-70, y, x+95, y+26), 182, 349, fill="#e7e5b8", width=3)
    d.polygon([(0,360),(96,293),(175,209),(255,291),(310,267),(384,331),
               (467,277),(530,293),(665,250),(760,285),(912,230),(1085,318),
               (1170,278),(1280,334),(1280,545),(0,545)], fill="#709581")
    d.polygon([(0,399),(150,352),(310,365),(465,347),(670,425),(849,357),
               (1020,342),(1280,376),(1280,720),(0,720)], fill="#859760")
    d.polygon([(0,462),(194,432),(408,480),(648,422),(910,470),(1280,430),
               (1280,720),(0,720)], fill="#a4a165")
    d.polygon([(485,720),(955,720),(842,609),(759,520),(678,449),(640,438),
               (638,448),(693,513),(739,607)], fill="#cda06d")
    d.line([(504,720),(735,614),(692,529),(642,451)], fill="#e1b783", width=4)
    for _ in range(450):
        x, y = rng.randrange(w), rng.randrange(453, 720)
        if 518 < x < 885 and y > 525:
            continue
        d.line((x,y,x-3,y-rng.randrange(2,10)), fill=rng.choice(["#999559","#b5ad72","#bcb476"]))

    def hut(x, y, s):
        d.ellipse((x-87*s,y-10*s,x+100*s,y+10*s),fill="#82865a")
        d.rounded_rectangle((x-78*s,y-70*s,x+78*s,y), radius=int(12*s),fill="#c98759")
        d.polygon([(x-100*s,y-66*s),(x,y-155*s),(x+100*s,y-66*s)],fill="#81543d")
        for i in range(-7,8):
            d.line((x+i*s,y-146*s,x+i*13*s,y-67*s),fill="#a7754e",width=max(1,int(2*s)))
        d.rounded_rectangle((x-17*s,y-51*s,x+17*s,y),radius=int(9*s),fill="#52382f")
        d.line((x-72*s,y-14*s,x-28*s,y-14*s),fill="#e7ad76",width=max(1,int(3*s)))
    hut(174,491,1.25)
    hut(357,452,.62)
    hut(1040,484,.94)
    hut(1158,459,.60)

    def person(x, y, s, role, facing=1, reach=0):
        def box(a,b,c,e):
            return (x+a*s,y+b*s,x+c*s,y+e*s)
        def line(points, color, width):
            d.line([(x+a*s,y+b*s) for a,b in points],fill=color,width=max(1,int(width*s)),joint="curve")
        def oval(a,b,c,e, color):
            d.ellipse(box(a,b,c,e),fill=color)
        skin = "#895038" if role == "elder" else "#975a3d"
        clothes = {"sara":"#e7ad38","elder":"#e6dfcf","mother":"#aa624c","child":"#5d8e82"}[role]
        oval(-38,-9,47,10,"#78754c")
        line([(-14,-54),(-18,-8)], skin,12)
        line([(14,-54),(17,-6)], skin,12)
        oval(-27,-13,-9,0,"#483831")
        oval(10,-13,29,0,"#483831")
        if role == "sara":
            d.rounded_rectangle(box(-38,-130,-4,-64),radius=max(1,int(s*9)),fill="#3e6f70")
        d.polygon([(x+a*s,y+b*s) for a,b in [(-21,-128),(18,-129),(36,-45),(-34,-45)]],fill=clothes)
        line([(-27,-55),(26,-55)],"#bc7938" if role=="sara" else "#be9980",3)
        line([(-17,-124),(-30,-105),(-26,-79)], "#f0e0cb" if role=="sara" else clothes,12)
        line([(17*facing,-118),(29*facing,-102),(reach*facing,-91)], skin,10)
        oval(reach*facing-6,-97,reach*facing+6,-85,skin)
        oval(-29,-192,29,-128,"#302722" if role in ("sara","child") else "#f1e7d5")
        if role=="sara":
            line([(-23,-174),(-29,-144),(-34,-125)],"#332721",9)
            line([(20,-175),(27,-148),(30,-131)],"#332721",9)
            oval(-39,-132,-30,-123,"#e7ad38")
            oval(25,-138,35,-129,"#e7ad38")
        oval(-21,-180,23,-134,skin)
        oval(-4+facing*9,-164,1+facing*9,-159,"#302722")
        d.arc(box(-3+facing*7,-155,10+facing*7,-144),6,171,fill="#512f29",width=max(1,int(2*s)))

    def can(x,y,s,color="#db9f30"):
        d.rounded_rectangle((x-23*s,y-25*s,x+22*s,y+28*s), radius=max(2,int(5*s)),fill="#a46c36",outline="#80512e",width=2)
        d.rounded_rectangle((x-19*s,y-26*s,x+18*s,y+23*s),radius=max(2,int(5*s)),fill=color)
        d.arc((x-10*s,y-39*s,x+12*s,y-14*s),180,359,fill="#88552f",width=max(2,int(4*s)))
        d.line((x-12*s,y-15*s,x+12*s,y+15*s),fill="#ae792d",width=3)

    def tree(x,y,s):
        d.ellipse((x-250*s,y-25*s,x+255*s,y+41*s),fill="#858957")
        d.polygon([(x-29*s,y),(x-10*s,y-173*s),(x-73*s,y-236*s),
                   (x-32*s,y-221*s),(x+8*s,y-172*s),(x+62*s,y-223*s),
                   (x+85*s,y-218*s),(x+21*s,y-150*s),(x+27*s,y)],fill="#765138")
        d.line((x+8*s,y-160*s,x+4*s,y-15*s),fill="#ab7950",width=max(1,int(s*5)))
        for dx,dy,a,b,color in [(-130,-265,105,68,"#4e744e"),(128,-245,111,62,"#547950"),
                                  (15,-296,130,76,"#5f8755"),(-48,-254,134,65,"#6c925b"),
                                  (100,-280,104,65,"#799b5c"),(-106,-307,102,60,"#82a260")]:
            d.ellipse((x+(dx-a)*s,y+(dy-b)*s,x+(dx+a)*s,y+(dy+b)*s),fill=color)
        for _ in range(105):
            dx,dy=rng.uniform(-191,191),rng.uniform(-358,-230)
            if (dx/198)**2+((dy+288)/76)**2 < 1:
                d.ellipse((x+dx*s,y+dy*s,x+(dx+9)*s,y+(dy+3)*s),fill=rng.choice(["#a4b574","#365e49","#719658"]))

    def sapling(x,y,s,pot=False):
        if pot:
            d.polygon([(x-19*s,y-5*s),(x+19*s,y-5*s),(x+12*s,y+21*s),(x-12*s,y+21*s)], fill="#af6447")
        else:
            d.ellipse((x-49*s,y-9*s,x+49*s,y+16*s),fill="#835d43")
        d.line((x,y,x+3*s,y-70*s),fill="#50694a",width=max(2,int(s*4)))
        for dx,dy in [(-25,-47),(11,-60),(-17,-76)]:
            d.ellipse((x+dx*s,y+dy*s,x+(dx+28)*s,y+(dy+13)*s),fill="#658f57")

    if shot_id in (0,1):
        if shot_id == 1:
            person(525,570,1.35,"mother")
        person(670,587,1.22,"sara",-1,36)
    elif shot_id in (2,3):
        person(515,593,1.35,"sara",1,48 if shot_id==3 else 21)
        person(745,588,1.50,"elder",-1,30)
        can(691,501,1.2)
    elif shot_id == 4:
        person(655,609,2.10,"elder",-1,35)
        can(562,462,1.5)
    elif shot_id == 5:
        person(560,580,1.40,"sara",1,43)
        can(620,485,1.2)
        person(765,575,1.34,"elder",1,27)
    elif shot_id == 6:
        person(515,586,1.48,"elder",1,78)
        person(764,586,1.33,"sara",-1,79)
        sapling(637,462,1.24,True)
    elif shot_id == 7:
        person(537,586,1.32,"sara",1,66)
        can(634,484,.77,"#77b4bd")
        for i in range(8):
            x,y=646+i*7,492+i*10
            d.ellipse((x,y,x+4,y+7),fill="#b2e5de")
        sapling(703,570,1.18)
    else:
        tree(632,565,1.06 if shot_id == 8 else 1.19)
        if shot_id >= 9:
            person(458,560,.68,"child",1,36)
            person(543,576,.6,"child",-1,33)
            person(697,569,.71,"elder",-1,18)
            person(796,578,.94,"sara",-1,31)
            d.ellipse((489,545,507,563),fill="#bc6b42")

    # Fine, seeded flecks give the flat colours a paper texture.
    layer = Image.new("RGBA", im.size)
    grain = ImageDraw.Draw(layer)
    for _ in range(17500):
        x,y=rng.randrange(w),rng.randrange(h)
        grain.point((x,y), fill=rng.choice([(45,34,24,30),(255,244,215,45)]))
    return Image.alpha_composite(im.convert("RGBA"),layer).convert("RGB")


def generate_illustrations(board: dict) -> None:
    folder = config.KEYFRAMES
    folder.mkdir(parents=True, exist_ok=True)
    manifest_path = folder / "illustrations.json"
    manifest = read_json(manifest_path)
    assets = [("character_sara.png", 0, board.get("character_seed", 1000))]
    assets += [(f"shot_{s['id']:02d}.png", s["id"], s["seed"]) for s in board["shots"]]
    renderer = sha256_text(Path(__file__).read_text(encoding="utf-8"))
    for name, shot_id, seed in assets:
        target = folder / name
        digest = sha256_text(f"{renderer}|{shot_id}|{seed}")
        if target.exists() and manifest.get(name) == digest:
            print(f"  cached {name}")
            continue
        render_scene(shot_id,seed).save(target)
        manifest[name] = digest
        write_json(manifest_path, manifest)
