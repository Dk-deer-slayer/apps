#!/usr/bin/env python3
"""Generate labelled in-app preview renders for every catalog app.
These are mock renders based on each app's real UI/features (not phone captures).
Output: screenshots/<app-id>-1.png .. -3.png  (540x960)
"""
import json, math, os, random, textwrap
from PIL import Image, ImageDraw, ImageFont, ImageFilter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "screenshots")
W, H = 540, 960
FB = "/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf"
FR = "/usr/share/fonts/truetype/noto/NotoSans-Regular.ttf"
def font(s, b=True):
    p = FB if b else FR
    if not os.path.exists(p): p = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if b else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
    return ImageFont.truetype(p, s)

# id: (scene, top colour, bottom colour, accent, [screen titles], [screen captions])
APPS = {
 "ham-listener-nz": ("radio",(10,16,34),(8,40,52),(53,208,127),["DMR  •  TG91 World","Mt Climie  ZL2VH","441 repeaters"],["Live talkgroup audio, screen-off","Your local repeaters, one tap away","Search NZ + AU repeaters"]),
 "flappy-kiwi": ("flappy",(86,170,230),(250,170,90),(232,24,32),["Score  18","Thug Life skin","Best  24  •  Gold next"],["Tap to flap through the pipes","9 unlockable skins + trails","Medals and saved best"]),
 "blackout-store": ("store",(8,8,12),(30,8,14),(232,24,32),["Featured Apps","Daily rewards","App page + previews"],["Games, tools and social apps","Coins, streaks and spin wheel","Install, update, screenshots"]),
 "possum-whack": ("whack",(16,42,30),(8,24,18),(255,190,60),["0:42  •  Score 860","Golden possum!","Combo  x5"],["Whack possums, spare the kiwi","Golden bonus rounds","Fast 60-second rounds"]),
 "kiwi-runner": ("runner",(70,160,90),(24,70,44),(255,210,80),["Distance  1,240 m","Double jump!","Worms  23  •  Berries  6"],["Jump, duck, dodge the bush","Logs, rocks and branches","Collect worms and berries"]),
 "kiwi-snake": ("snake",(18,54,34),(10,34,22),(140,230,90),["Score  340","Berry bonus!","Best  720"],["Swipe to steer the kiwi snake","Timed berry bonuses","Speed ramps up"]),
 "bush-memory": ("memory",(34,80,58),(16,48,38),(255,210,100),["Level 2  •  Moves 14","Match!  Tui","3 stars"],["Match NZ animal pairs","Kiwi, tui, kea and more","Timer, moves and stars"]),
 "deer-dash": ("dash",(96,150,90),(40,84,52),(255,170,70),["Distance  2,310 m","Apple streak  x8","Best  4,020 m"],["3-lane deer runner","Dodge trees, grab apples","Jump and duck"]),
 "deer-hunting": ("hunting",(52,72,44),(24,40,28),(232,170,80),["Red deer  •  Roar","Sunrise 06:12  •  Moon 78%","Wind  NW  14 km/h"],["Species and roar calendar","Sun, moon and wind offline","Hunt log"]),
 "nz-fishing": ("fishing",(18,80,120),(10,44,80),(90,210,230),["High tide  14:26","Snapper  •  Bite time","Knot guide"],["Tide estimates, 10 ports","Species and solunar times","Catch log, fully offline"]),
 "toolbox-nz": ("toolbox",(26,28,34),(12,12,16),(255,190,60),["Torch  •  SOS","Morse  •  SOS","Compass  128° SE"],["Torch, strobe and SOS","Morse translator and quiz","Converter, level, timer"]),
 "bush-defence": ("defence",(36,84,48),(18,52,32),(255,120,80),["Wave 7  •  Lives 16","Spotlight tower","Upgrade  •  Sell"],["Stop pests reaching the nest","Trap, spotlight, fence, spray","Escalating waves"]),
 "trout-fishing": ("trout",(40,130,170),(16,70,110),(255,170,90),["Cast power  82%","Strike!","Rainbow trout  2.4 kg"],["Drag-back casting","Tension-meter fights","Species, size and weight"]),
 "deer-range": ("range",(90,130,80),(48,84,48),(255,90,70),["Target  40 m","Wind  →  6 km/h","Score  86 / 100"],["Steel deer targets","Wind drift and sway","20–60 m, moving targets"]),
 "kiwi-bricks": ("bricks",(24,24,52),(12,12,30),(90,200,255),["Level 3  •  Lives 3","Multi-ball!","Combo  x12"],["NZ brick layouts","Wide, laser and slow power-ups","Multi-hit and steel bricks"]),
 "bush-brawl": ("brawl",(70,36,60),(26,14,34),(232,24,32),["REAL 3D  •  Round 2","Combo  x9","Koro  •  Final rung"],["Joystick + orbit camera","8 fighters, 5 stages","Arcade, Versus, Survival"]),
 "possum-patrol": ("patrol",(10,18,34),(6,10,20),(255,230,140),["Wave 4  •  Eggs 6","Headshot  x2","Protect the kiwi!"],["Spotlight shooter","Drag aim, FIRE, reload","Protected natives cost you"]),
 "bush-survival": ("survival",(66,140,90),(22,64,44),(255,190,80),["Day 3  •  Health 82","Craft  •  Bee box","Rain coming"],["Real 3D bush survival","Garden, bees, watchtower","20 quests, weather, guns"]),
 "blackout-ai": ("ai",(8,8,12),(24,8,14),(232,24,32),["Blackout AI","Image creation","Train  •  Owner only"],["Chat, code and maths on-device","Create images in-app","Owner-locked developer tools"]),
 "blackout-messenger": ("messenger",(8,8,12),(22,10,26),(232,24,32),["Chats","End-to-end encrypted","Video call"],["Messages, photos and stories","Encrypted between phones","Voice + video calls"]),
 "blackout-clips": ("clips",(10,8,16),(36,8,20),(232,24,32),["For You","Camera-first Create","Profile  •  Liked"],["Full-screen swipe feed","Record, sounds, Story/Clip/Live","Friends-only or public clips"]),
}

def lerp(a,b,t): return tuple(int(a[i]+(b[i]-a[i])*t) for i in range(3))
def rr(d,box,r,fill=None,outline=None,width=1): d.rounded_rectangle(box,radius=r,fill=fill,outline=outline,width=width)
def txt(d,xy,s,size=24,fill=(255,255,255),bold=True,anchor="la"):
    d.text(xy,s,font=font(size,bold),fill=fill,anchor=anchor)
def wrap(d,s,size,maxw):
    words,lines,cur=s.split(),[],""
    for w in words:
        t=(cur+" "+w).strip()
        if d.textlength(t,font=font(size,False))<=maxw: cur=t
        else: lines.append(cur);cur=w
    if cur:lines.append(cur)
    return lines

def bg(d,top,bot):
    for y in range(H): d.line([(0,y),(W,y)],fill=lerp(top,bot,y/H))
def hills(d,base,col,amp=70,seed=1):
    rnd=random.Random(seed); pts=[(0,H)]
    for x in range(0,W+40,40): pts.append((x,base+math.sin(x/90+seed)*amp+rnd.randint(-14,14)))
    pts.append((W,H)); d.polygon(pts,fill=col)
def trees(d,y,n,col,seed=2):
    rnd=random.Random(seed)
    for i in range(n):
        x=rnd.randint(0,W); h=rnd.randint(70,150)
        d.polygon([(x,y-h),(x-26,y),(x+26,y)],fill=col); d.rectangle([x-4,y,x+4,y+22],fill=(60,40,26))
def stars(d,n=60,seed=3):
    rnd=random.Random(seed)
    for _ in range(n):
        x,y=rnd.randint(0,W),rnd.randint(0,520); r=rnd.choice([1,2,2,3]); d.ellipse([x-r,y-r,x+r,y+r],fill=(255,255,240))
def kiwi(d,cx,cy,s=1.0,shades=False):
    d.ellipse([cx-70*s,cy-52*s,cx+70*s,cy+52*s],fill=(122,84,52))
    d.ellipse([cx+28*s,cy-58*s,cx+88*s,cy-4*s],fill=(140,98,60))
    d.line([(cx+82*s,cy-18*s),(cx+150*s,cy+34*s)],fill=(230,210,170),width=max(3,int(7*s)))
    d.ellipse([cx+52*s,cy-38*s,cx+64*s,cy-26*s],fill=(20,16,12))
    for dx in (-30,26):
        d.line([(cx+dx*s,cy+48*s),(cx+dx*s,cy+82*s)],fill=(90,60,36),width=max(3,int(8*s)))
        d.line([(cx+dx*s,cy+82*s),(cx+(dx+22)*s,cy+82*s)],fill=(90,60,36),width=max(3,int(6*s)))
    if shades:
        for i in range(4): d.rectangle([cx+(34+i*15)*s,cy-46*s,cx+(48+i*15)*s,cy-30*s],fill=(10,10,12))
        d.arc([cx-30*s,cy-6*s,cx+58*s,cy+62*s],20,160,fill=(255,205,60),width=max(3,int(7*s)))
def deer(d,cx,cy,s=1.0,col=(150,104,66)):
    d.ellipse([cx-95*s,cy-45*s,cx+95*s,cy+45*s],fill=col)
    d.line([(cx+70*s,cy-30*s),(cx+122*s,cy-105*s)],fill=col,width=max(6,int(30*s)))
    d.ellipse([cx+98*s,cy-140*s,cx+168*s,cy-92*s],fill=col)
    for dx in (-14,16):
        d.line([(cx+(126+dx)*s,cy-132*s),(cx+(104+dx*2)*s,cy-205*s)],fill=(226,206,170),width=max(3,int(7*s)))
        d.line([(cx+(114+dx)*s,cy-172*s),(cx+(88+dx)*s,cy-188*s)],fill=(226,206,170),width=max(3,int(6*s)))
    for dx in (-62,-30,48,78):
        d.line([(cx+dx*s,cy+38*s),(cx+dx*s,cy+118*s)],fill=col,width=max(4,int(13*s)))
def possum(d,cx,cy,s=1.0,gold=False):
    c=(255,196,64) if gold else (128,128,140)
    d.ellipse([cx-58*s,cy-44*s,cx+58*s,cy+44*s],fill=c)
    d.ellipse([cx-34*s,cy-92*s,cx+34*s,cy-28*s],fill=c)
    for dx in (-30,30): d.polygon([(cx+(dx-16)*s,cy-78*s),(cx+dx*s,cy-122*s),(cx+(dx+16)*s,cy-78*s)],fill=c)
    for dx in (-16,16): d.ellipse([cx+(dx-7)*s,cy-68*s,cx+(dx+7)*s,cy-54*s],fill=(16,14,18))
    d.ellipse([cx-8*s,cy-50*s,cx+8*s,cy-38*s],fill=(240,150,160))
def panel(d,box,fill=(0,0,0,120)):
    ov=Image.new("RGBA",(W,H),(0,0,0,0)); od=ImageDraw.Draw(ov)
    od.rounded_rectangle(box,radius=22,fill=fill); return ov
def chip(d,x,y,s,acc,fill=(18,18,24)):
    w=d.textlength(s,font=font(21))+34; rr(d,[x,y,x+w,y+42],21,fill=fill,outline=acc,width=2); txt(d,(x+w/2,y+21),s,21,anchor="mm"); return x+w+10
def button(d,box,s,acc):
    rr(d,box,26,fill=acc); txt(d,((box[0]+box[2])/2,(box[1]+box[3])/2),s,25,anchor="mm")

def scene(img,d,kind,v,acc):
    rnd=random.Random(hash(kind)%999+v*17)
    if kind in ("flappy","runner","dash","survival","hunting","range","defence","brawl"):
        d.ellipse([400,110,492,202],fill=(255,214,110)); hills(d,560,(38,92,58),55,4); hills(d,680,(24,66,42),45,9); trees(d,760,9,(16,52,34),5)
    if kind=="radio":
        for i,(lab,val) in enumerate([("DMR","TG91  •  ON AIR"),("D-STAR","REF030C"),("P25","RagChew"),("ANALOG","FM Hub")]):
            y=210+i*132; rr(d,[36,y,504,y+104],20,fill=(14,26,40),outline=(44,80,100),width=2)
            txt(d,(62,y+24),lab,25); txt(d,(62,y+58),val,22,(170,220,200),False)
            if i==v%4:
                d.ellipse([438,y+28,486,y+76],fill=acc); txt(d,(462,y+52),"▶",24,anchor="mm")
        for i in range(18):
            h=18+abs(math.sin(i*1.3+v))*54; d.rounded_rectangle([52+i*25,820-h,66+i*25,820],radius=6,fill=acc)
    elif kind=="flappy":
        for x,gap in [(90,330),(330,470)]:
            d.rectangle([x,120,x+86,gap-105],fill=(52,170,80)); d.rectangle([x,gap+105,x+86,830],fill=(52,170,80))
            d.rectangle([x-8,gap-132,x+94,gap-102],fill=(38,140,64)); d.rectangle([x-8,gap+102,x+94,gap+132],fill=(38,140,64))
        kiwi(d,230,430+v*40,0.9,shades=(v==1)); txt(d,(270,150),str(12+v*6),72,anchor="mm")
    elif kind=="store":
        names=["Clips","Messenger","Survival","Flappy","AI","Ham","Brawl","Fishing","Patrol"]
        for i,n in enumerate(names):
            x=42+(i%3)*158; y=215+(i//3)*178
            rr(d,[x,y,x+132,y+132],28,fill=(24,24,32),outline=(58,58,70),width=2)
            d.ellipse([x+34,y+22,x+98,y+86],fill=acc if i%3==0 else (52,52,66)); txt(d,(x+66,y+54),n[0],34,anchor="mm"); txt(d,(x+66,y+112),n,19,anchor="mm")
        button(d,[70,712,470,772],"Install",acc)
    elif kind=="whack":
        stars(d,40)
        for r in range(3):
            for c in range(3):
                x,y=105+c*165,300+r*165; d.ellipse([x-72,y+42,x+72,y+82],fill=(52,36,24))
                if (r*3+c+v)%3==0: possum(d,x,y,0.85,gold=(r==1 and c==1))
        if v==2: kiwi(d,270,790,0.65)
    elif kind=="runner":
        d.rectangle([0,742,W,830],fill=(92,64,40)); kiwi(d,190,650,1.0)
        d.rounded_rectangle([350,690,500,742],radius=24,fill=(104,72,44))
        for x in (90,300,450): d.ellipse([x,560,x+34,594],fill=(232,80,90))
    elif kind=="snake":
        pts=[(90,700),(90,560),(230,560),(230,420),(390,420),(390,300)]
        d.line(pts,fill=(120,210,90),width=46,joint="curve")
        for x,y in pts: d.ellipse([x-23,y-23,x+23,y+23],fill=(120,210,90))
        kiwi(d,410,285,0.55); d.ellipse([120,300,158,338],fill=(232,80,90)); d.ellipse([430,650,462,682],fill=(255,205,80))
    elif kind=="memory":
        labels=["Kiwi","Tui","Kea","Weka","Takahe","Morepork","Kakapo","Huia"]
        for i,lab in enumerate(labels):
            x=48+(i%2)*238; y=205+(i//2)*150
            face=(i+v)%3==0; rr(d,[x,y,x+206,y+122],20,fill=(245,240,220) if face else (24,70,52),outline=acc,width=3)
            txt(d,(x+103,y+61),lab if face else "?",30,(30,50,40) if face else (255,255,255),anchor="mm")
    elif kind=="dash":
        for i,x in enumerate([90,270,450]): d.polygon([(x-70,850),(x,300),(x+70,850)],fill=(70,120,72) if i==1 else (56,102,62))
        deer(d,270,620,0.95)
        for x,y in [(120,430),(420,520),(270,360)]: d.ellipse([x-24,y-24,x+24,y+24],fill=(232,60,60))
    elif kind=="hunting":
        deer(d,255,560,1.25)
        for i,s in enumerate(["Red","Fallow","Sika","Rusa"]): chip(d,42+i*122,790,s,acc)
    elif kind=="fishing":
        d.rectangle([0,520,W,900],fill=(16,96,150))
        for i in range(7): d.arc([-80+i*30,500+i*48,620,640+i*48],0,180,fill=(140,220,240),width=5)
        d.ellipse([390,150,478,238],fill=(245,245,230)); d.ellipse([420,142,492,226],fill=(18,80,120))
        for i,h in enumerate([60,110,170,230,180,120]):
            x=55+i*78; d.rounded_rectangle([x,800-h,x+44,800],radius=10,fill=acc)
    elif kind=="toolbox":
        if v==0:
            d.polygon([(270,250),(90,760),(450,760)],fill=(255,240,180)); d.rounded_rectangle([225,180,315,280],radius=18,fill=(40,40,48)); button(d,[150,790,390,850],"SOS",acc)
        elif v==1:
            txt(d,(270,330),"• • •  – – –  • • •",44,anchor="mm"); txt(d,(270,430),"S O S",54,acc,anchor="mm")
            rr(d,[60,540,480,650],20,fill=(24,26,34),outline=acc,width=2); txt(d,(270,595),"Tap to flash Morse",25,anchor="mm")
        else:
            d.ellipse([110,250,430,570],outline=(220,220,230),width=8); d.polygon([(270,280),(300,410),(270,540),(240,410)],fill=acc)
            txt(d,(270,225),"N",34,anchor="mm"); txt(d,(270,640),"128°  SE",38,anchor="mm")
    elif kind=="defence":
        path=[(0,300),(360,300),(360,520),(120,520),(120,740),(540,740)]
        d.line(path,fill=(196,164,110),width=74,joint="curve")
        for x,y in [(120,410),(450,410),(250,630),(450,640)]:
            d.rectangle([x-34,y-34,x+34,y+34],fill=(70,90,110)); d.ellipse([x-20,y-20,x+20,y+20],fill=acc)
        for x,y in [(80,300),(300,300),(360,470),(190,740)]: possum(d,x,y,0.5)
        kiwi(d,480,735,0.5)
    elif kind=="trout":
        d.rectangle([0,560,W,900],fill=(22,110,160))
        for i in range(6): d.arc([-60,540+i*52,600,680+i*52],0,180,fill=(150,225,245),width=5)
        d.line([(70,760),(180,430)],fill=(70,50,34),width=10); d.arc([180,250,500,560],180,320,fill=(255,255,255),width=3)
        d.ellipse([300,640,470,720],fill=(210,140,90)); d.polygon([(300,680),(245,640),(245,720)],fill=(190,110,70))
        d.ellipse([425,665,445,685],fill=(20,20,24))
        rr(d,[60,800,480,838],19,fill=(30,40,50)); rr(d,[60,800,390,838],19,fill=acc)
    elif kind=="range":
        for r,c in [(150,(240,240,240)),(112,(40,40,48)),(76,(240,240,240)),(42,acc)]:
            d.ellipse([270-r,430-r,270+r,430+r],fill=c)
        deer(d,270,430,0.72,(90,90,100))
        d.line([(40,820),(270,470)],fill=(255,255,255),width=3)
    elif kind=="bricks":
        cols=[(232,80,80),(255,170,60),(255,220,80),(90,210,120),(80,180,255),(170,110,255)]
        for r in range(6):
            for c in range(6):
                if (r+c+v)%7==0: continue
                x,y=36+c*80,215+r*58; rr(d,[x,y,x+68,y+44],8,fill=cols[r])
        d.ellipse([330,650,366,686],fill=(255,255,255)); rr(d,[190,790,390,822],16,fill=acc)
    elif kind=="brawl":
        d.ellipse([60,700,480,830],fill=(52,36,58)); d.ellipse([110,725,430,805],outline=acc,width=5)
        for cx,col in [(180,(220,90,70)),(360,(80,140,230))]:
            d.ellipse([cx-34,360,cx+34,428],fill=(232,190,150)); d.rounded_rectangle([cx-48,428,cx+48,590],radius=24,fill=col)
            d.line([(cx-40,470),(cx-105,540)],fill=col,width=24); d.line([(cx+40,470),(cx+105,520)],fill=col,width=24)
            d.line([(cx-26,590),(cx-58,710)],fill=(34,34,44),width=26); d.line([(cx+26,590),(cx+66,710)],fill=(34,34,44),width=26)
        rr(d,[42,205,250,232],13,fill=(50,50,60)); rr(d,[42,205,205,232],13,fill=(90,220,120))
        rr(d,[290,205,498,232],13,fill=(50,50,60)); rr(d,[350,205,498,232],13,fill=(90,220,120))
        d.ellipse([52,760,172,880],outline=(255,255,255),width=4); d.ellipse([92,800,132,840],fill=(255,255,255))
    elif kind=="patrol":
        stars(d,70); d.polygon([(270,850),(40,240),(500,240)],fill=(255,242,190))
        for x,y,g in [(140,430,False),(390,380,True),(270,590,False)]: possum(d,x,y,0.9,g)
        kiwi(d,105,720,0.55); d.ellipse([420,700,505,770],fill=(245,238,215))
        d.ellipse([408,760,512,864],fill=acc); txt(d,(460,812),"FIRE",26,anchor="mm")
    elif kind=="survival":
        trees(d,720,11,(18,64,40),8); deer(d,390,610,0.8)
        d.polygon([(120,720),(210,560),(300,720)],fill=(120,84,52)); d.rectangle([188,650,232,720],fill=(60,40,26))
        for i,lab in enumerate(["HP","Food","Water"]):
            y=215+i*48; txt(d,(42,y),lab,20); rr(d,[130,y,360,y+24],12,fill=(20,40,30)); rr(d,[130,y,130+int(230*(0.85-i*0.18)),y+24],12,fill=acc)
        d.ellipse([42,760,162,880],outline=(255,255,255),width=4); d.ellipse([82,800,122,840],fill=(255,255,255))
    elif kind=="ai":
        if v==1:
            rr(d,[52,220,488,620],26,fill=(40,60,110)); d.ellipse([350,280,440,370],fill=(255,205,100)); hills(d,500,(30,90,70),40,6)
            button(d,[70,700,470,764],"Create image",acc)
        else:
            rr(d,[150,230,488,330],24,fill=(44,44,56)); txt(d,(180,262),"Build me a game idea",24,False)
            txt(d,(58,390),"B",34,acc); 
            for i,s in enumerate(["Here's a bush survival","loop with quests, weather","and crafting tiers…"]): txt(d,(105,390+i*42),s,25,(225,225,232),False)
            rr(d,[42,760,430,836],38,fill=(26,26,34),outline=(70,70,84),width=2); txt(d,(72,786),"Message Blackout AI",23,(160,160,172),False)
            d.ellipse([442,758,518,834],fill=acc); txt(d,(480,796),"↑",34,anchor="mm")
    elif kind=="messenger":
        if v==2:
            rr(d,[52,205,488,760],28,fill=(44,60,90)); d.ellipse([195,300,345,450],fill=(232,190,150)); d.rounded_rectangle([150,470,390,700],radius=40,fill=(70,110,170))
            rr(d,[356,228,468,390],20,fill=(30,40,60)); d.ellipse([392,258,432,298],fill=(232,190,150))
            for x,c in [(150,(70,70,84)),(270,acc),(390,(70,70,84))]: d.ellipse([x-42,790,x+42,874],fill=c)
        else:
            rows=[("Mate","See you at the hut",True),("Crew","Photo sent",False),("Family","Call when free",True),("Hunting","Roar trip Saturday",False)]
            for i,(n,m,on) in enumerate(rows):
                y=215+i*138; d.ellipse([42,y,126,y+84],fill=(70,70,92) if i%2 else acc); txt(d,(84,y+42),n[0],32,anchor="mm")
                txt(d,(148,y+12),n,27); txt(d,(148,y+52),m,22,(170,170,182),False)
                if on: d.ellipse([112,y+62,132,y+82],fill=(53,208,127))
            rr(d,[42,700,498,762],31,fill=(24,24,32),outline=acc,width=2); txt(d,(74,718),"End-to-end encrypted",23,(200,200,210),False)
    elif kind=="clips":
        hills(d,620,(70,40,70),70,12); d.ellipse([360,180,470,290],fill=(255,150,90)); deer(d,240,610,1.05,(40,28,36))
        txt(d,(180,205),"Following",24,(220,220,228),False,anchor="mm"); txt(d,(340,205),"For You",26,anchor="mm"); d.line([(292,238),(388,238)],fill=acc,width=5)
        for i,lab in enumerate(["12.4K","438","2.1K"]): txt(d,(462,470+i*105),lab,23,anchor="mm")
        txt(d,(42,735),"@outdoorclipsnz",27); txt(d,(42,778),"Sunrise hike  #nz #outdoors",22,(225,225,232),False)
        chip(d,42,688,"Original Audio",acc)
        if v==1:
            d.ellipse([205,690,335,820],outline=(255,255,255),width=7); d.ellipse([232,717,308,793],fill=acc)
    # generic bottom nav for app-like screens
    if kind in ("store","ai","messenger","clips","radio","toolbox","hunting","fishing"):
        d.rectangle([0,884,W,H],fill=(10,10,14))
        for i,lab in enumerate(["Home","Explore","Create","Friends","Profile"] if kind=="clips" else ["Home","Apps","Games","Updates","Profile"] if kind=="store" else ["Chats","Calls","People","Updates","Profile"] if kind=="messenger" else ["Main","Guide","Log","More","Profile"]):
            x=54+i*108; d.ellipse([x-11,902,x+11,924],fill=acc if i==(v%3) else (150,150,162)); txt(d,(x,938),lab,15,(220,220,228) if i==(v%3) else (150,150,162),False,anchor="mm")

def render(app_id):
    kind,top,bot,acc,titles,caps=APPS[app_id]
    cat=json.load(open(os.path.join(ROOT,"catalog.json")))
    entry=next(a for a in cat["apps"] if a["id"]==app_id)
    icon=None
    ip=os.path.join(ROOT,"icons",os.path.basename(entry["iconUrl"]))
    if os.path.exists(ip):
        icon=Image.open(ip).convert("RGBA"); icon.thumbnail((64,64))
    for v in range(3):
        img=Image.new("RGB",(W,H)); d=ImageDraw.Draw(img,"RGBA")
        bg(d,top,bot); scene(img,d,kind,v,acc)
        # header
        ov=Image.new("RGBA",(W,H),(0,0,0,0)); od=ImageDraw.Draw(ov)
        od.rounded_rectangle([-20,-30,W+20,168],radius=28,fill=(0,0,0,118)); img.paste(Image.alpha_composite(img.convert("RGBA"),ov).convert("RGB"),(0,0)); d=ImageDraw.Draw(img,"RGBA")
        if icon: img.paste(icon,(28,30),icon)
        txt(d,(108,34),entry["name"][:26],27)
        txt(d,(108,72),titles[v],22,(225,225,232),False)
        # caption card (above nav / bottom)
        y=792 if kind in ("store","ai","messenger","clips","radio","toolbox","hunting","fishing") else 838
        # only add caption if scene bottom is free-ish; keep small
        rr(d,[28,y,512,y+64],18,fill=(0,0,0,150))
        txt(d,(48,y+12),caps[v][:44],21)
        txt(d,(48,y+38),"Preview render",15,(190,190,200),False)
        img=img.filter(ImageFilter.UnsharpMask(radius=1.2,percent=60,threshold=2))
        img.save(os.path.join(OUT,f"{app_id}-{v+1}.png"),optimize=True)

if __name__=="__main__":
    os.makedirs(OUT,exist_ok=True)
    for app_id in APPS: render(app_id); print(app_id)
