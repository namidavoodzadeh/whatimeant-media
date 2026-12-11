import json, sys, base64, subprocess, os, wave, struct, math, random
from playwright.sync_api import sync_playwright
FS = 'node_modules/@fontsource/'
FONTS = [('Inter',500,'inter/files/inter-latin-500-normal.woff2'),('Inter',600,'inter/files/inter-latin-600-normal.woff2'),
 ('Manrope',700,'manrope/files/manrope-latin-700-normal.woff2'),('Manrope',800,'manrope/files/manrope-latin-800-normal.woff2'),
 ('Newsreader',500,'newsreader/files/newsreader-latin-500-normal.woff2'),('Caveat',600,'caveat/files/caveat-latin-600-normal.woff2')]
def font_css():
    out=[]
    for f,w,p in FONTS:
        b=base64.b64encode(open(FS+p,'rb').read()).decode()
        out.append(f"@font-face{{font-family:{f};font-weight:{w};font-display:block;src:url(data:font/woff2;base64,{b}) format('woff2')}}")
    return '\n'.join(out)

SR=44100
def tone(f, dur, amp, decay):
    n=int(SR*dur); return [amp*math.sin(2*math.pi*f*i/SR)*math.exp(-decay*i/SR) for i in range(n)]
def sfx_events(spec):
    ev=[]
    for e in spec['els']:
        if e['k']=='thread':
            for m in e['msgs']:
                if not m.get('dots') and m['t']>0.05: ev.append((m['t'],'pop'))
        if e['k']=='opts':
            for i,_ in enumerate(e['items']): ev.append((e['t']+i*e.get('gap',.3),'tick'))
            if e.get('win_t') is not None: ev.append((e['win_t'],'ding'))
        if e['k']=='cd':
            for s in range(int(round(e['until']-e['t']))): ev.append((e['t']+s,'tick'))
        if e['k'] in ('card','end'): ev.append((e['t'],'whoosh'))
    return ev
def write_sfx(spec, path):
    n=int(SR*spec['duration']); buf=[0.0]*n
    snd={'pop':tone(880,.09,.5,45)+[0]*10,'tick':tone(1400,.04,.35,90),'ding':[a+b for a,b in zip(tone(1320,.5,.35,6),tone(1980,.5,.15,8))]}
    random.seed(3); wh=[(random.random()*2-1)*.18*math.sin(math.pi*i/(SR*.35)) for i in range(int(SR*.35))]
    snd['whoosh']=wh
    for t,k in sfx_events(spec):
        s=snd[k]; o=int(t*SR)
        for i,v in enumerate(s):
            if o+i<n: buf[o+i]+=v
    with wave.open(path,'w') as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes(b''.join(struct.pack('<h',int(max(-1,min(1,v))*32000)) for v in buf))

def render(spec_path, outdir, music=None):
    spec=json.load(open(spec_path)); sid=spec['id']; os.makedirs(outdir,exist_ok=True)
    html=open('scene.html').read().replace('/*FONTS*/',font_css()).replace('<script>','<script>window.SPEC='+json.dumps(spec)+';',1)
    fps=30; N=int(round(spec['duration']*fps)); silent=f'{outdir}/{sid}.silent.mp4'
    ff=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','image2pipe','-framerate',str(fps),'-c:v','mjpeg','-i','-','-c:v','libx264','-preset','veryfast','-crf','20','-pix_fmt','yuv420p',silent],stdin=subprocess.PIPE)
    with sync_playwright() as p:
        br=p.chromium.launch(); pg=br.new_page(viewport={'width':1080,'height':1920}); pg.set_content(html)
        pg.evaluate("Promise.all([...document.fonts].map(f=>f.load()))"); pg.wait_for_timeout(300)
        for i in range(N):
            pg.evaluate(f"renderAt({i/fps})"); ff.stdin.write(pg.screenshot(type='jpeg',quality=92))
        br.close()
    ff.stdin.close(); ff.wait()
    sfx=f'{outdir}/{sid}.sfx.wav'; write_sfx(spec,sfx)
    # TikTok version: sfx only (CML track is added by TikTok via API)
    subprocess.run(['ffmpeg','-y','-loglevel','error','-i',silent,'-i',sfx,'-c:v','copy','-c:a','aac','-b:a','160k','-shortest',f'{outdir}/{sid}-tt.mp4'],check=True)
    if music:
        d=spec['duration']
        subprocess.run(['ffmpeg','-y','-loglevel','error','-i',silent,'-i',sfx,'-stream_loop','-1','-i',music,'-filter_complex',
          f"[2:a]atrim=0:{d},volume=0.35,afade=t=out:st={d-0.8}:d=0.8[m];[1:a][m]amix=inputs=2:normalize=0,loudnorm=I=-14:TP=-1.5[a]",
          '-map','0:v','-map','[a]','-c:v','copy','-c:a','aac','-b:a','160k','-t',str(d),f'{outdir}/{sid}-ig.mp4'],check=True)
    os.remove(silent); print('ok',sid)

if __name__=='__main__':
    render(sys.argv[1], sys.argv[2], sys.argv[3] if len(sys.argv)>3 else None)
