import numpy as np,cv2,cma,sys,json
Z=np.load('terr.npz');h2,A,B,D=Z['h2'],Z['A'],Z['B'],int(Z['D']);F=np.load('fr.npz');fr,ts=F['fr'],F['ts']
def pyr(a,n):
    r=[a]
    for _ in range(n):r.append(cv2.pyrDown(r[-1]))
    return r
PA=pyr(A,2);PB=pyr(B,4)
# mascara: cabina oscura + borde
mt=fr[120:560].astype('f4');mean=mt.mean(0);mx=np.percentile(mt[::5],90,axis=0);dia=np.zeros((720,720),'u1');cv2.fillPoly(dia,[np.array([[410,12],[706,311],[311,706],[12,410]])],1)
mask0=((mx>62)&(dia>0)).astype('u1');mask0=cv2.erode(cv2.morphologyEx(mask0,cv2.MORPH_OPEN,np.ones((9,9))),np.ones((9,9)))
def norm(I,M,s):
    I=I.astype('f4');g=lambda a:cv2.GaussianBlur(a,(0,0),s);w=g(M)+1e-3;m=g(I*M)/w;v=np.sqrt(np.maximum(g(((I-m)**2)*M)/w,1e-6));return (I-m)/(v+.0)
class Ren:
    def __init__(s,n,f=565.):
        s.n=n;c=(np.arange(n)+.5)*720/n;u,v=np.meshgrid(c-360,c-360);s.r=np.stack([u/f,-v/f,np.ones_like(u)],-1).astype('f4');s.f=f*n/720;s.M=(cv2.resize(mask0*1.,(n,n),interpolation=cv2.INTER_AREA)>.9).astype('f4')
    def __call__(s,p):
        x,y,z,az,dn,ro=p;a,d,r=np.radians([az,dn,ro]);R=s.r;cx,sx=np.cos(r),np.sin(r)
        X=R[...,0]*cx-R[...,1]*sx;Y=R[...,0]*sx+R[...,1]*cx;W=R[...,2]
        Y2=Y*np.cos(d)-W*np.sin(d);W2=Y*np.sin(d)+W*np.cos(d)
        # azimut desde el norte: adelante=(sin a, -cos a) en (x este, z sur); derecha=(cos a, sin a)
        dx=W2*np.sin(a)+X*np.cos(a);dz=-W2*np.cos(a)+X*np.sin(a);dy=Y2
        sky=dy>-.012;dy=np.where(sky,-.012,dy);t=-y/dy
        for _ in range(4):
            H=cv2.remap(h2,((x+dx*t)/2+D).astype('f4'),((z+dz*t)/2+D).astype('f4'),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE);t=.35*t+.65*np.maximum((H-y)/dy,1)
        PX=(x+dx*t);PZ=(z+dz*t);foot=t/s.f/np.sqrt(np.maximum(-dy,.05))
        out=np.zeros((s.n,s.n),'f4');inA=(np.abs(PX)<800)&(np.abs(PZ)<800)
        for k,q in enumerate(PB):
            sc=2*2**k;m=(np.clip(np.floor(np.log2(np.maximum(foot,1e-3)/2)+.5),0,4)==k)
            if m.any(): out=np.where(m,cv2.remap(q,((PX/2+D)/2**k).astype('f4'),((PZ/2+D)/2**k).astype('f4'),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE),out)
        for k,q in enumerate(PA):
            lv=np.floor(np.log2(np.maximum(foot,1e-3)/.5)+.5);m=inA&(np.clip(lv,0,9)==k)
            if m.any(): out=np.where(m,cv2.remap(q,((PX*2+1640)/2**k).astype('f4'),((PZ*2+1640)/2**k).astype('f4'),cv2.INTER_LINEAR),out)
        return out,sky,t
def frame(T,n):
    k=int(round((T+71)*2));return cv2.resize(fr[k],(n,n),interpolation=cv2.INTER_AREA).astype('f4')
class Cost:
    def __init__(s,T,n,sig,f=565.):
        s.R=Ren(n,f);s.sig=sig;I=frame(T,n);g=cv2.resize(mean,(n,n),interpolation=cv2.INTER_AREA);s.I=norm(np.log(I+4)-np.log(g+4),s.R.M,sig);s.M=s.R.M>0
    def __call__(s,p):
        o,sky,t=s.R(p);m=s.M&~sky&(t<1800)
        if m.sum()<200:return 1.
        b=norm(np.log(cv2.GaussianBlur(o,(0,0),.6)+.08),s.R.M*(~sky),s.sig);a=s.I[m];b=np.clip(b[m],-4,4);a=np.clip(a,-4,4);return 1-np.corrcoef(a,b)[0,1]
def opt(T,p0,sg,n=120,sig=9,pop=24,it=60,f=565.,seed=1,reg=None):
    c=Cost(T,n,sig,f);sg=np.array(sg,float);p0=np.array(p0,float)
    fn=lambda q:c(p0+q*sg)+(0 if reg is None else reg(p0+q*sg))
    es=cma.CMAEvolutionStrategy([0]*6,.5,dict(popsize=pop,maxiter=it,verbose=-9,seed=seed));es.optimize(fn);return p0+es.result.xbest*sg,es.result.fbest
