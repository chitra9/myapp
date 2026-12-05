import numpy as np, wave
from scipy.signal import lfilter, butter
SR=44100; BPM=128; BEAT=60/BPM; BAR=BEAT*4; DUR=32.0
N=int(SR*DUR); rng=np.random.default_rng(7)
def mtof(n): return 440*2**((n-69)/12)
def lp(x,fc,order=2): b,a=butter(order,fc/(SR/2),'low'); return lfilter(b,a,x)
def hp(x,fc,order=2): b,a=butter(order,fc/(SR/2),'high'); return lfilter(b,a,x)
def saw(f,n,det=0.0,ph=0.0):
    t=np.arange(n)/SR; return 2*((f*(1+det)*t+ph)%1)-1
def place(buf,sig,t0,g=1.0,pan=0.0):
    i=int(t0*SR)
    if i>=N or i<0: return
    sig=sig[:N-i]*g
    buf[0][i:i+len(sig)]+=sig*(1-max(pan,0)); buf[1][i:i+len(sig)]+=sig*(1+min(pan,0))
drums=[np.zeros(N),np.zeros(N)]; music=[np.zeros(N),np.zeros(N)]; fx=[np.zeros(N),np.zeros(N)]
# --- drum sounds
n=int(.5*SR); t=np.arange(n)/SR
kick=np.sin(2*np.pi*np.cumsum(46+150*np.exp(-t*38))/SR)*np.exp(-t*7)
kick+=hp(rng.standard_normal(n),3000)*np.exp(-t*300)*.5
kick=np.tanh(kick*1.8)
n=int(.3*SR); t=np.arange(n)/SR
clap=sum(hp(rng.standard_normal(n),1200)*np.exp(-np.clip(t-d,0,None)*40)*(t>=d) for d in (0,.012,.024))*.35
clap=lp(clap,9000)+np.sin(2*np.pi*200*t)*np.exp(-t*30)*.25
n=int(.07*SR); t=np.arange(n)/SR; hat=hp(rng.standard_normal(n),7000)*np.exp(-t*90)*.3
n=int(.3*SR); t=np.arange(n)/SR; ohat=hp(rng.standard_normal(n),6000)*np.exp(-t*16)*.22
# --- timeline helpers
nb=int(DUR/BEAT)+1
kick_times=[]
def bar_t(b): return b*BAR
DROP=2; FINAL=14      # bars where drops hit (3.75s and 26.25s)
for b in range(int(DUR/BAR)+1):
    t0=bar_t(b)
    full = (b>=DROP and b<12) or b>=FINAL
    light = b in (12,13)                    # pre-final tension: hats+snare roll, kick out
    intro = b<DROP
    for k in range(16):
        tk=t0+k*BAR/16
        if full or b==1:
            if k%2==0 and b!=1: place(drums,hat,tk,.7,.3)
        if full and k%2==1: place(drums,hat,tk,.55,-.3)
        if full and k%4==2: place(drums,ohat,tk,.9,.2)
        if light and k%2==0: place(drums,hat,tk,.8,.3)
        if intro and b==0 and k%4==0: place(drums,hat,tk,.5,.3)
    if full:
        for q in range(4):
            place(drums,kick,t0+q*BEAT,1.0); kick_times.append(t0+q*BEAT)
        place(drums,clap,t0+BEAT,.9); place(drums,clap,t0+3*BEAT,.9)
    if b==1:                                  # kick-less build with snare roll
        for q in range(2): pass
# snare rolls into drops
def roll(start_bar,beats=4):
    t0=bar_t(start_bar)+ (4-beats)*BEAT
    steps=int(beats*4*(2 if beats>2 else 2))
    L=beats*BEAT
    cnt=int(beats*8)
    for i in range(cnt):
        tt=t0+i*L/cnt; g=.25+.75*i/cnt
        place(drums,clap,tt,g*.8)
roll(1,4); roll(13,4)
# --- music: chords Am F C G, bass, lead stabs, pad
chords=[[57,60,64],[53,57,60],[48,52,55],[55,59,62]]; roots=[33,29,36,31]
for b in range(int(DUR/BAR)+1):
    t0=bar_t(b); ch=chords[b%4]; r=roots[b%4]
    n=int(BAR*SR*1.05); t=np.arange(n)/SR
    # pad (always), filter opens towards drops
    pad=sum(saw(mtof(x),n,0.003)+saw(mtof(x),n,-0.003,.3) for x in ch)/6
    fc = 700+ 2500*min(1,(b%DROP if b<DROP else 2)/1.5) if b<DROP else 3000
    pad=lp(pad,fc)*np.minimum(t/.3,1)*np.minimum((BAR*1.05-t)/.3,1)*.5
    place(music,pad,t0,.55,-.3); place(music,pad,t0+.012,.55,.3)
    full = (b>=DROP and b<12) or b>=FINAL
    if full or b in (12,13):
        # rolling bass 8ths with octave jumps
        for k in range(8):
            tk=t0+k*BEAT/2; nt=r+(12 if k%4==3 else 0)
            n=int(BEAT/2*SR*.95); tt=np.arange(n)/SR
            ba=lp(saw(mtof(nt),n)+.6*np.sin(2*np.pi*mtof(nt-12)*tt),1400)
            ba*=np.minimum(tt/.004,1)*np.exp(-tt*3.2)*.9
            place(music,ba,tk,.8)
    if full:
        # supersaw stab pattern: x..x..x. x..x.x..
        pat=[0,3,6,8,11,13]
        for k in pat:
            tk=t0+k*BAR/16; n=int(.28*SR); tt=np.arange(n)/SR
            st=sum(saw(mtof(x+12),n,d,ph) for x in ch for d,ph in ((0,0),(.006,.2),(-.006,.5)))/9
            st=lp(st,4500)*np.exp(-tt*9)*np.minimum(tt/.003,1)*.7
            place(music,st,tk,.65,-.25 if k%2 else .25)
        # sparkly arp on top
        for k in range(16):
            tk=t0+k*BAR/16; nt=ch[(k*2)%3]+24; n=int(.14*SR); tt=np.arange(n)/SR
            pl=(np.sin(2*np.pi*mtof(nt)*tt)+.3*np.sin(2*np.pi*mtof(nt)*2*tt))*np.exp(-tt*20)*.13
            place(music,pl,tk,1.0,.5 if k%2 else -.5)
# --- FX: risers and impacts
def riser(t0,dur):
    n=int(dur*SR); tt=np.arange(n)/SR; x=hp(rng.standard_normal(n),2000)
    x=x*(tt/dur)**2*.7
    f=np.sin(2*np.pi*np.cumsum(200+1800*(tt/dur)**2)/SR)*(tt/dur)*.25
    place(fx,x+f,t0,1.0,0)
def impact(t0):
    n=int(1.4*SR); tt=np.arange(n)/SR
    boom=np.sin(2*np.pi*np.cumsum(70*np.exp(-tt*1.5)+30)/SR)*np.exp(-tt*2.5)*1.0
    wsh=lp(rng.standard_normal(n),6000)*np.exp(-tt*3)*.35
    place(fx,boom+wsh,t0,1.0)
riser(bar_t(DROP)-BAR*1.0,BAR*1.0); riser(bar_t(FINAL)-BAR*1.0,BAR*1.0)
impact(bar_t(DROP)); impact(bar_t(FINAL))
# --- sidechain on music from kicks (and drop impacts)
duck=np.ones(N)
for tk in kick_times:
    i=int(tk*SR); m=int(.22*SR); tt=np.arange(min(m,N-i))/SR
    duck[i:i+len(tt)]*=1-.8*np.exp(-tt*16)
mix=[drums[c]*1.0+music[c]*duck+fx[c]*.9 for c in (0,1)]
# fade in/out + master
f=int(2.2*SR); fade=np.ones(N); fade[-f:]=np.linspace(1,0,f)**1.5; fade[:int(.02*SR)]=np.linspace(0,1,int(.02*SR))
out=[]
for c in (0,1):
    x=mix[c]*fade; out.append(x)
m=max(np.abs(out[0]).max(),np.abs(out[1]).max())
out=[np.tanh(x/m*1.9)/np.tanh(1.9)*.92 for x in out]
pcm=(np.stack(out,1)*32767).astype('<i2')
w=wave.open('beat-hype-32s.wav','wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes()); w.close()
print('ok')
