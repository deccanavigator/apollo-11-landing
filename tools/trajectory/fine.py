from fit import *;import multiprocessing as mp
from back import horizon
from scipy.interpolate import UnivariateSpline as US, interp1d
t=json.load(open('trk.json'));K=np.array([float(k) for k in t]);V=np.array(list(t.values()));m=(K>=74)&(K<=190)&(V[:,6]<.5);K=K[m];V=V[m]
pos=[US(K,V[:,i],k=5,s=len(K)*s**2) for i,s in((0,.5),(1,.6),(2,.45))];ang=[interp1d(K,V[:,i]) for i in(3,4,5)]
def A(T):
    p0=np.array([*[float(q(T)) for q in pos],*[float(a(T)) for a in ang]]);c=Cost(T,150,10)
    b=None
    for s in(1,2):
        es=cma.CMAEvolutionStrategy([0]*3,.5,dict(popsize=12,maxiter=16,verbose=-9,seed=s));sg=np.array([2.5,2.5,2.5]);es.optimize(lambda q:c(np.r_[p0[:3],p0[3:]+q*sg]))
        if b is None or es.result.fbest<b[1]:b=(p0[3:]+es.result.xbest*sg,es.result.fbest)
    return [T,*b[0],b[1]]
# cadena hacia atras: registra un fotograma con el siguiente a traves del plano del suelo
n=200;R=Ren(n)
def rays(a,d,r):
    a,d,r=np.radians([a,d,r]);cr,sr=np.cos(r),np.sin(r);o=[]
    for X0,Y0,W0 in np.eye(3):
        X=X0*cr-Y0*sr;Y=X0*sr+Y0*cr;Y2=Y*np.cos(d)-W0*np.sin(d);W2=Y*np.sin(d)+W0*np.cos(d);o.append([W2*np.sin(a)+X*np.cos(a),Y2,-W2*np.cos(a)+X*np.sin(a)])
    return np.array(o).T
gm=cv2.resize(mean,(n,n),interpolation=cv2.INTER_AREA);NF={}
def nf(T):
    if T not in NF:
        I=frame(T,n);NF[T]=norm(np.log(I+4)-np.log(gm+4),R.M,9).astype('f4')
    return NF[T]
FW=lambda q:np.interp(q,[13,24,37,61,74],[76.2,57.9,39.6,25,22.65]);AL=lambda q:np.interp(q,[13,24,37,61,67,71,74],np.array([3000,2000,1000,750,700,600,575])*.3048)+8
def P(T):
    g=np.arange(T,74,.25);x=float(pos[0](74))+sum(FW(q+.125)*.25 for q in g);return np.array([x,AL(T),float(pos[2](74))-(x-float(pos[0](74)))*.047])
def link(T2,a2,T1,a0):
    # imagen T1 predicha a partir de T2
    r1=R.r.reshape(-1,3);I1=nf(T1).ravel();N2=nf(T2);M2=R.M;p1=P(T1);p2=P(T2);B2=rays(*a2)
    def c(q):
        D1=r1@rays(*(a0+q)).T;far=D1[:,1]>-.03;s=-p1[1]/np.where(far,-1,D1[:,1]);X=p1+D1*s[:,None]-p2;c2=X@B2;z=c2[:,2]
        u=(c2[:,0]/z*565/720*n+n/2-.5).astype('f4').reshape(n,n);v=(-c2[:,1]/z*565/720*n+n/2-.5).astype('f4').reshape(n,n)
        w=cv2.remap(N2,u,v,cv2.INTER_LINEAR).ravel();k=cv2.remap(M2,u,v,cv2.INTER_LINEAR).ravel();ok=(k>.99)&(M2.ravel()>.99)&~far
        return 1. if ok.sum()<1500 else 1-np.corrcoef(np.clip(I1[ok],-4,4),np.clip(w[ok],-4,4))[0,1]
    b=None
    for s in(1,2):
        es=cma.CMAEvolutionStrategy([0]*3,.5,dict(popsize=12,maxiter=18,verbose=-9,seed=s));es.optimize(lambda q:c(q*2.));
        if b is None or es.result.fbest<b[1]:b=(a0+es.result.xbest*2,es.result.fbest)
    return b
if __name__=='__main__':
    with mp.get_context('fork').Pool(2) as pool:a=pool.map(A,list(np.arange(74,190.1,.5)),chunksize=4)
    a=np.array(a);print('74-190 coste',np.median(a[:,4]),a[:,4].max());b=[];T=74.;cur=a[:3,1:4].mean(0)
    while T>12.6:
        q,f=link(T,cur,T-.5,cur);T-=.5;cur=q;h=horizon(T);b.append([T,*q,f,*( (h[0],h[1]) if h else (np.nan,np.nan))])
    b=np.array(b);np.savez('fine.npz',a=a,b=b)
    for r in b[::6]:print(r.round(2).tolist())
