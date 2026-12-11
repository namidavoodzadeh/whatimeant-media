import json, sys, base64, os
from playwright.sync_api import sync_playwright
from render import font_css
CSS="""*{box-sizing:border-box;margin:0;padding:0}body{width:1080px;overflow:hidden;-webkit-font-smoothing:antialiased}
#s{position:absolute;inset:0;background:#FBF3E8;color:#173E40;font-family:Inter,'Noto Color Emoji';padding:0 150px 0 90px;display:flex;flex-direction:column;justify-content:center}
.tall #s{padding-top:220px;padding-bottom:380px}.wide #s{padding-top:100px;padding-bottom:120px}
.n{font:800 34px Manrope;letter-spacing:.08em;color:#C9866A;margin-bottom:22px;text-transform:uppercase}
h1{font:800 96px/1.05 Manrope,'Noto Color Emoji';letter-spacing:-.03em;text-wrap:balance}
.sub{font:500 42px/1.3 Inter;color:#586A6B;margin-top:30px}
.pair{display:flex;gap:28px;margin:10px 0 38px}
.bub{font:500 64px Inter,'Noto Color Emoji';padding:22px 44px;border-radius:50px;background:#ECE6DE;color:#1C1C1E}
.bub.cold{opacity:.75}.bub.warm{background:linear-gradient(180deg,#1E90FF,#0A7CF0);color:#fff}
.vs{font:600 34px Inter;color:#586A6B;align-self:center}
.q{font:500 68px/1.16 Newsreader,'Noto Color Emoji';text-wrap:balance}
.src{font:600 30px Inter;color:#586A6B;margin-top:30px}
.end #s{background:radial-gradient(90% 70% at 30% 30%,#1F4C4E,#173E40 55%,#10302F);color:#FFF2DE}
.end .q{font-size:84px}.sig{font:600 62px Caveat;color:#F2B18D;margin-top:60px}
.pg{position:absolute;right:160px;font:600 30px Inter;color:#8FA3A3}.tall .pg{top:236px}.wide .pg{top:60px}"""
def slide(s,i,n):
    k=s['kind'];h=''
    if k=='cover':h=f"<h1>{s['title']}</h1><div class='sub'>{s['sub']}</div>"
    elif k=='fact':h=f"<div class='n'>{s['n']}</div><div class='pair'><div class='bub cold'>{s['a']}</div><div class='vs'>vs</div><div class='bub warm'>{s['b']}</div></div><div class='q'>{s['text']}</div><div class='src'>{s['src']}</div>"
    elif k=='end':h=f"<div class='q'>{s['title']}</div><div class='sig'>— what I meant to say</div>"
    pg='' if k=='end' else f"<div class='pg'>{i+1}/{n}</div>"
    return f"<div id='s'>{h}</div>{pg}"
P=json.load(open(sys.argv[1]));out=sys.argv[2];os.makedirs(out,exist_ok=True)
with sync_playwright() as p:
    br=p.chromium.launch()
    for h,tag in [(1920,'tt'),(1350,'ig')]:
        pg=br.new_page(viewport={'width':1080,'height':h})
        for i,s in enumerate(P['slides']):
            pg.set_content(f"<html><head><meta charset=utf-8><style>{font_css()}{CSS}</style></head><body class='{'tall' if h==1920 else 'wide'} {s['kind']}'>{slide(s,i,len(P['slides']))}</body></html>")
            pg.evaluate("Promise.all([...document.fonts].map(f=>f.load()))");pg.wait_for_timeout(150)
            pg.screenshot(path=f"{out}/{P['id']}-{tag}-{i+1}.jpg",type='jpeg',quality=92)
    br.close()
print('ok')
