"""Generate the public profile. Run with --preview for an offline sample."""
import io, json, os, random, re, subprocess, sys
from html import escape
from pathlib import Path
from urllib.request import urlopen
from PIL import Image, ImageDraw, ImageFont, ImageOps

os.chdir(Path(__file__).resolve().parent)
cfg = json.loads(Path('profile.json').read_text())
demo = '--preview' in sys.argv
out = Path('assets')
out.mkdir(exist_ok=True)
owner = 'Meet-Jasoliya'
bg = '#09090e'
red = '#ff343f'
white = '#fff4f2'
gray = '#b6acb6'
colors = [bg, '#18151c', '#311119', '#54101b', '#861322', '#b71927',
          '#e62130', red, '#ff6264', '#ff9990', '#ffd0bd', white, gray]
# Each number is a five-bit row in the LED typeface.
letters = dict(zip('ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789-._ ', [
[14,17,17,31,17,17,17],[30,17,17,30,17,17,30],[15,16,16,16,16,16,15],
[30,17,17,17,17,17,30],[31,16,16,30,16,16,31],[31,16,16,30,16,16,16],
[15,16,16,23,17,17,15],[17,17,17,31,17,17,17],[31,4,4,4,4,4,31],
[7,2,2,2,2,18,12],[17,18,20,24,20,18,17],[16,16,16,16,16,16,31],
[17,27,21,21,17,17,17],[17,25,21,19,17,17,17],[14,17,17,17,17,17,14],
[30,17,17,30,16,16,16],[14,17,17,17,21,18,13],[30,17,17,30,20,18,17],
[15,16,16,14,1,1,30],[31,4,4,4,4,4,4],[17,17,17,17,17,17,14],
[17,17,17,17,17,10,4],[17,17,17,21,21,21,10],[17,17,10,4,10,17,17],
[17,17,10,4,4,4,4],[31,1,2,4,8,16,31],[14,17,19,21,25,17,14],
[4,12,4,4,4,4,14],[14,17,1,2,4,8,31],[30,1,1,14,1,1,30],
[2,6,10,18,31,2,2],[31,16,16,30,1,1,30],[14,16,16,30,17,17,14],
[31,1,2,4,8,8,8],[14,17,17,14,17,17,14],[14,17,17,15,1,1,14],
[0,0,0,31,0,0,0],[0,0,0,0,0,6,6],[0,0,0,0,0,0,31],[0]*7]))
def hero(photo):
    name = cfg['name'].upper()
    assert 1 <= len(name) <= 14 and set(name)<=letters.keys(), 'Use 1–14 Latin letters, digits, spaces, . - or _'
    rng = random.Random(17)
    canvas = Image.new('P',(1080,344))
    canvas.putpalette(bytes.fromhex(''.join(c[1:] for c in colors)).ljust(768,b'\0'))
    d = ImageDraw.Draw(canvas)
    def label(x,y,s,size,color):
        font = ImageFont.truetype('DejaVuSansMono.ttf',size)
        while font.getlength(s)>712:
            size -= 1
            font = ImageFont.truetype('DejaVuSansMono.ttf',size)
        d.text((x,y),s,font=font,fill=color,anchor='lm')
    label(336,44,'MEET JASOLIYA   /   GUJARAT, INDIA   '+('' if not demo else '•   preview'),20,8)
    label(336,265,cfg['headline'],27,11)
    label(336,306,'@'+owner if not demo else 'github.com   /   profile README',19,12)
    d.line((310,30,310,314),1,2)
    if photo:
        photo = photo.crop(tuple(round(v*photo.width) for v in (.21,.17,.73,.69)))
        pic = ImageOps.autocontrast(ImageOps.fit(ImageOps.exif_transpose(photo).convert('RGB').getchannel('R'),(66,66)),cutoff=2)
    else:
        # Original terminal bot used until a GitHub avatar is available.
        pic = Image.new('L',(44,44))
        p = ImageDraw.Draw(pic)
        p.line((22,6,22,13),145,2)
        p.rectangle((20,4,24,7),245)
        p.rounded_rectangle((3,17,40,28),3,135)
        p.rounded_rectangle((6,11,37,34),6,175,225,2)
        p.rounded_rectangle((9,15,34,29),4,12)
        p.line((14,19,17,22,14,25),250,2)
        p.line((22,25,28,25),235,2)
        p.rectangle((13,35,30,37),110)
        p.rectangle((10,38,33,40),180)
    pic=pic.resize((66,66),Image.Resampling.NEAREST)
    cells=[]
    for j in range(66):
        for i in range(66):
            val=pic.getpixel((i,j))
            cells.append((28+i*4,40+j*4,3,1+round(val/28.4),rng.random()*15+j*.12))
    pitch=min(25,708//(len(name)*6-1))
    for k,ch in enumerate(name):
        for j,row in enumerate(letters[ch]):
            for i in range(5):
                x=k*6+i
                if row & (16>>i):
                    cells.append((336+x*pitch,153-7*pitch//2+j*pitch,pitch-2,
                                  rng.choice([6,7,7,7,8]),2+21*x/(len(name)*6)+rng.random()*3))
    frames=[]
    for t in range(40):
        f=canvas.copy()
        pen=ImageDraw.Draw(f)
        for x,y,w,c,start in cells:
            level=1 if t<start else (min(c+2,10) if t-start<2 else c)
            if w>5 and t>=27 and abs(x-330-(t-27)*65)<45:
                level=10
            pen.rectangle((x,y,x+w-1,y+w-1),level)
        frames.append(f)
    frames[0].save(out/'signal.gif',save_all=True,append_images=frames[1:],duration=[70]*39+[6000],loop=0,optimize=False)

query = """
query($login:String!){
 user(login:$login){
 avatarUrl(size:460)
 followers{totalCount}
 contributionsCollection{contributionCalendar{totalContributions weeks{contributionDays{contributionCount weekday}}}}
 repositories(first:100,ownerAffiliations:[OWNER],privacy:PUBLIC,isFork:false,orderBy:{field:PUSHED_AT,direction:DESC}){
 totalCount nodes{name description url stargazerCount primaryLanguage{name} isArchived}
 }
 pinnedItems(first:6,types:[REPOSITORY]){nodes{... on Repository{name description url isPrivate}}}
 }
}"""
def fetch():
    if demo:
        return None, None
    assert re.fullmatch('[a-zA-Z0-9-]+', owner), 'Set GITHUB_REPOSITORY_OWNER or use --preview'
    raw=subprocess.check_output(['gh','api','graphql','-f','query='+query,'-f','login='+owner])
    u=json.loads(raw)['data']['user']
    with urlopen(u['avatarUrl'],timeout=20) as response:
        return Image.open(io.BytesIO(response.read())),u

def panel(filename,title,cmd,h):
    global parts
    parts=[f'<svg xmlns="http://www.w3.org/2000/svg" width="1080" height="{h}" viewBox="0 0 1080 {h}">',
    '<style>text{font-family:ui-monospace,Consolas,monospace} @media(prefers-reduced-motion:no-preference){.row{animation:show .45s backwards}@keyframes show{from{opacity:0;transform:translateY(8px)}to{opacity:1;transform:translateY(0)}}}</style>',
    f'<rect width="1080" height="{h}" fill="{bg}"/>']
    box(32,31,13,13,red)
    txt(60,46,title,white,25)
    txt(285,46,cmd,gray,19)
def box(x,y,w,h,c):
    parts.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="2" fill="{c}"/>')
def txt(x,y,s,c=white,size=22):
    parts.append(f'<text x="{x}" y="{y}" font-size="{size}" fill="{c}">{escape(str(s))}</text>')
def save(file):
    (out/file).write_text('\n'.join(parts+['</svg>']),encoding='utf8')
def group(i):
    parts.append(f'<g class="row" style="animation-delay:{i*.12:.2f}s">')
def end():
    parts.append('</g>')

def intro():
    lines=cfg['about']
    assert lines and all(len(s)<=65 for s in lines), 'Keep each about line within 65 characters'
    panel('story','about','git log --graph',96+len(lines)*50)
    box(39,93,3,50*(len(lines)-1),colors[4])
    for i,line in enumerate(lines):
        group(i)
        y=102+i*50
        box(33,y-15,15,15,red)
        txt(69,y,'HEAD' if i==0 else 'HEAD~'+str(i),colors[8],20)
        txt(178,y,line)
        end()
    save('story.svg')
    stack=cfg['stack']
    assert stack and all(len(item)<=15 for item in stack)
    panel('stack','stack','ls ~/tools',90+((len(stack)+3)//4)*65)
    for i,item in enumerate(stack):
        group(i)
        x,y=32+258*(i%4),75+65*(i//4)
        box(x,y,237,50,colors[1])
        txt(x+14,y+33,'>',red)
        txt(x+42,y+33,item)
        end()
    save('stack.svg')

def activity(u):
    from collections import Counter
    repos=u['repositories']
    cal=u['contributionsCollection']['contributionCalendar']
    langs=Counter(r['primaryLanguage']['name'] for r in repos['nodes'] if r['primaryLanguage'])
    panel('activity','activity','contributions / past year',466)
    for i,(key,value) in enumerate([('contributions',cal['totalContributions']),('public originals',repos['totalCount']),('active days',sum(d['contributionCount']>0 for w in cal['weeks'] for d in w['contributionDays']))]):
        x=32+i*350
        txt(x,116,f'{value:,}',white,42)
        txt(x,150,key,gray)
    weeks=cal['weeks']
    pitch=1016//len(weeks)
    for i,week in enumerate(weeks):
        group(i/5)
        for day in week['contributionDays']:
            v=day['contributionCount']
            box(32+i*pitch,184+day['weekday']*pitch,pitch-3,pitch-3,colors[1 if not v else min(9,3+v.bit_length())])
        end()
    txt(32,363,'Primary languages  /  recent public originals',gray,20)
    n=sum(langs.values())
    for i,(name,count) in enumerate(langs.most_common(4)):
        x=32+i*254
        txt(x,403,name[:12]+' '+format(count/n,'.0%'),white,21)
        box(x,420,223,10,colors[2])
        box(x,420,round(223*count/n),10,red)
    if not n:
        txt(32,408,'No language data yet.')
    save('activity.svg')

def clean(s):
    return re.sub(r'([\\*_`\[\]<>|~])',r'\\\1',' '.join(s.split()))
def readme(u):
    md=['![Animated pixel profile for '+cfg['name']+'](assets/signal.gif)',
        '![About — '+clean(' '.join(cfg['about']))+'](assets/story.svg)',
        '![Stack — '+clean(', '.join(cfg['stack']))+'](assets/stack.svg)']
    md.insert(1,'**Meet Jasoliya** · Flutter & Game Developer · Gujarat, India')
    links=dict(cfg['links'])
    if u:
        md.append('![GitHub contributions and language usage](assets/activity.svg)')
        links['All repositories']='https://github.com/'+owner+'?tab=repositories'
        pins=[r for r in u['pinnedItems']['nodes'] if r and not r['isPrivate']]
        recent=[r for r in u['repositories']['nodes'] if not r['isArchived']]
        projects=cfg['projects'] or [r for r in (pins+recent) if r['name'].lower()!=owner.lower()]
    else:
        projects=cfg['projects']
    seen=set()
    for r in projects:
        url=r['url']
        if url in seen: continue
        if not seen: md.append('### 🟥 Featured projects')
        assert re.fullmatch(r'https://[^\s<>]+',url)
        md.append('**['+clean(r['name'])+'](<'+url+'>)**  \n'+clean(r.get('description') or 'View repository'))
        seen.add(url)
        if len(seen)==4: break
    if links:
        md.append(' · '.join(f'[{clean(k)}](<{v}>)' for k,v in links.items() if re.fullmatch(r'https://[^\s<>]+',v)))
    path=Path('readme.md')
    start,stop='<!-- pixel:start -->','<!-- pixel:end -->'
    old=path.read_text() if path.exists() else ''
    block=start+'\n\n'+'\n\n'.join(md)+'\n\n'+stop
    if start in old and stop in old:
        path.write_text(old.split(start)[0]+block+old.split(stop,1)[1])
    else:
        path.write_text(block+'\n\n'+old)

if __name__=='__main__':
    photo,user=fetch()
    hero(photo)
    intro()
    if user: activity(user)
    readme(user)
