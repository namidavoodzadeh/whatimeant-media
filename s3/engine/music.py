# Procedural lo-fi bed: soft plucked chords, sub thump, brushed hats. 92 bpm, 32 s, loops. Free, made in code.
import wave, struct, math, random, sys
SR=44100; BPM=92; beat=60/BPM; dur=32
n=int(SR*dur); L=[0.0]*n; random.seed(11)
def add(o, samples, g=1.0):
    for i,v in enumerate(samples):
        if 0<=o+i<n: L[o+i]+=v*g
def pluck(f, d=1.4, a=0.12):
    m=int(SR*d); return [a*(math.sin(2*math.pi*f*i/SR)+0.35*math.sin(4*math.pi*f*i/SR)+0.12*math.sin(6*math.pi*f*i/SR))*math.exp(-3.2*i/SR)*(min(1,i/200)) for i in range(m)]
def pad(fs, d, a=0.035):
    m=int(SR*d); return [a*sum(math.sin(2*math.pi*f*i/SR) for f in fs)*min(1,i/(SR*.4))*min(1,(m-i)/(SR*.4)) for i in range(m)]
def kick():
    m=int(SR*.25); return [0.5*math.sin(2*math.pi*(55+60*math.exp(-30*i/SR))*i/SR)*math.exp(-14*i/SR) for i in range(m)]
def hat(a=0.05):
    m=int(SR*.05); return [a*(random.random()*2-1)*math.exp(-80*i/SR) for i in range(m)]
nt=lambda m:440*2**((m-69)/12)
prog=[[60,64,67,71],[57,60,64,67],[53,57,60,64],[55,59,62,64]]  # Cmaj7 Am7 Fmaj7 G6
bar=4*beat; t=0.0; k=0
while t<dur:
    ch=prog[k%4]; o=int(t*SR)
    add(o,pad([nt(x) for x in ch],bar))
    for s,idx in [(0,0),(0.75,2),(1.5,1),(2,3),(2.75,2),(3.5,1)]:
        add(int((t+s*beat)*SR),pluck(nt(ch[idx]+12),a=0.07))
    add(o,pluck(nt(ch[0]-12),d=2,a=0.14))
    for b in range(4):
        if b in (0,2): add(int((t+b*beat)*SR),kick(),0.6)
        for h in (0,0.5): add(int((t+(b+h)*beat)*SR),hat(0.04 if h else 0.025))
    t+=bar; k+=1
peak=max(abs(v) for v in L) or 1
with wave.open(sys.argv[1] if len(sys.argv)>1 else 'music.wav','w') as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes(b''.join(struct.pack('<h',int(v/peak*0.8*32000)) for v in L))
