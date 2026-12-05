import numpy as np, wave, sys
SR=44100
def note(n): return 440*2**((n-69)/12)
def make(bpm,dur,out,seed,drop_bar=4):
    rng=np.random.default_rng(seed)
    N=int(SR*dur); L=np.zeros(N); R=np.zeros(N)
    beat=60/bpm; s16=beat/4
    def add(sig,t0,pan=0.0,g=1.0):
        i=int(t0*SR)
        if i>=N: return
        sig=sig[:N-i]*g
        L[i:i+len(sig)]+=sig*(1-max(pan,0)); R[i:i+len(sig)]+=sig*(1+min(pan,0))
    def env(n,a,d): 
        t=np.arange(n)/SR; return np.minimum(t/a,1)*np.exp(-t/d)
    # sounds
    n=int(.35*SR); t=np.arange(n)/SR
    kick=np.sin(2*np.pi*(45*t+ 90*(1-np.exp(-t*30))/30 ))*np.exp(-t*9)
    kick=np.sin(2*np.pi*np.cumsum(50+110*np.exp(-t*40))/SR)*np.exp(-t*8)
    n=int(.25*SR); t=np.arange(n)/SR
    nz=rng.standard_normal(n); clap=(nz-np.roll(nz,1))*np.exp(-t*22)*.5
    clap+=np.sin(2*np.pi*190*t)*np.exp(-t*25)*.3
    n=int(.06*SR); t=np.arange(n)/SR
    nz=rng.standard_normal(n); hat=(nz-np.roll(nz,1))*np.exp(-t*80)*.35
    n=int(.25*SR); t=np.arange(n)/SR
    nz=rng.standard_normal(n); ohat=(nz-np.roll(nz,1))*np.exp(-t*14)*.25
    chords=[[57,60,64],[53,57,60],[48,52,55],[55,59,62]]  # Am F C G
    bassr=[33,29,36,31]
    bars=int(dur/(beat*4))+1
    for b in range(bars):
        t0=b*beat*4; ch=chords[b%4]; full=b>=drop_bar
        # pad
        n=int(beat*4*SR*1.02); tt=np.arange(n)/SR
        pad=sum(np.sin(2*np.pi*note(x)*tt)+.4*np.sin(2*np.pi*note(x)*2*tt+.3) for x in ch)/3
        pad*=np.minimum(tt/.6,1)*np.minimum((beat*4*1.02-tt)/.4,1)*.20
        add(pad,t0,-.2); add(pad*.9,t0+.01,.2)
        # arpeggio pluck (energy)
        for k in range(16):
            if (full or b>=2) and k%2==0 or full:
                nt=ch[(k*3)%3]+12*((k//4)%2+1)
                n=int(.18*SR); tt=np.arange(n)/SR
                pl=(np.sin(2*np.pi*note(nt)*tt)+.35*np.sin(2*np.pi*note(nt)*2*tt))*np.exp(-tt*14)*.16
                add(pl,t0+k*s16,(-.5 if k%4<2 else .5))
        for k in range(16):
            tk=t0+k*s16
            if b>=1 and k%2==0: add(hat,tk,.3,1.0 if k%4 else .8)
            if full and k%2==1: add(hat,tk,-.3,.5)
            if full and k%4==2: add(ohat,tk,.2)
        if full or b>=2:
            for q in range(4):
                add(kick,t0+q*beat,0,1.0)
            if full:
                add(clap,t0+beat,0,1.0); add(clap,t0+3*beat,0,1.0)
                # bass offbeat groove
                for k in (0,3,6,8,11,14):
                    nb=bassr[b%4]+(12 if k in(6,14) else 0)
                    n=int(s16*2.2*SR); tt=np.arange(n)/SR
                    ba=(np.sin(2*np.pi*note(nb)*tt)+.5*np.sin(2*np.pi*note(nb)*2*tt)+.25*np.sin(2*np.pi*note(nb)*3*tt))*np.minimum(tt/.005,1)*np.exp(-tt*5)*.55
                    add(ba,t0+k*s16,0)
        # riser into drop
        if b==drop_bar-1:
            n=int(beat*4*SR); tt=np.arange(n)/SR
            nz=rng.standard_normal(n); ris=(nz-np.roll(nz,1))*(tt/(beat*4))**2*.35
            add(ris,t0,0)
    # fade out, normalise
    f=int(2.0*SR); fade=np.ones(N); fade[-f:]=np.linspace(1,0,f); fade[:int(.05*SR)]*=np.linspace(0,1,int(.05*SR))
    L*=fade; R*=fade
    m=max(np.abs(L).max(),np.abs(R).max()); L=np.tanh(L/m*1.6)/np.tanh(1.6)*.9; R=np.tanh(R/m*1.6)/np.tanh(1.6)*.9
    pcm=(np.stack([L,R],1)*32767).astype('<i2')
    w=wave.open(out,'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes()); w.close()
make(116,60,'beat-promo-60s.wav',1,drop_bar=4)
make(128,32,'beat-fomo-32s.wav',2,drop_bar=2)
