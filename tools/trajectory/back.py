from fit import *;from multiprocessing import Pool
t=json.load(open('trk.json'));K=sorted(float(k) for k in t)
mean0=mean.copy()
# horizonte: fila del salto cielo/suelo por columnas
def horizon(T):
    I=cv2.GaussianBlur(fr[int(round((T+71)*2))],(0,0),1.5).astype('f4');pts=[]
    for x in range(300,560,6):
        top=int(abs(x-410)*(1 if x>410 else 1)*(299/308 if x>410 else 1))+10
        c=I[top:380,x];g=c[6:]-c[:-6];j=int(np.argmax(g))
        if g[j]>35 and c[:max(j,1)].max()<70:pts.append((x,top+j+3))
    if len(pts)<10:return None
    P=np.array(pts,float);
    for _ in range(4):
        q=np.polyfit(P[:,0],P[:,1],1);e=abs(np.polyval(q,P[:,0])-P[:,1]);P=P[e<max(3,1.5*np.median(e))]
        if len(P)<8:return None
    s=np.arctan(q[0]);y0=np.polyval(q,360)-360;d=-y0*np.cos(s);return np.degrees(np.arctan(d/565.)),np.degrees(s),len(P)
if __name__=='__main__':
    for T in np.arange(-40,74,2.):
        h=horizon(T);print(T,None if h is None else tuple(np.round(h,1)),end=' | ')
    print()
    P=[t[str(k)] for k in K[:6]];q=np.polyfit(np.array(K[:6])-74,np.array(P)[:,:6],1);print(q.round(2))
    def job(a):
        T,s=a;x=1127+22.6*(74-T)+.12*(74-T)**2;h=np.interp(T,[13,24,37,61,67,71,76],np.array([3000,2000,1000,750,700,600,540])*.3048)+18
        rg=np.random.RandomState(s);p0=[x+rg.uniform(-60,60),h+rg.uniform(-10,10),-80-1.1*(74-T)+rg.uniform(-30,30),275,np.interp(T,[40,74],[29,40.5])+rg.uniform(-4,4),5]
        p,f=opt(T,p0,[50,14,35,4,4,3],n=130,sig=8,pop=40,it=45,seed=s+1);return T,f,p
    import multiprocessing as mp
    globals()['job']=job
    with mp.get_context('fork').Pool(2) as pool:
        pass
    for T in (72,68,64,58,50):
        r=sorted([job((T,s)) for s in range(4)],key=lambda a:a[1]);print(T,[ (round(a[1],2),a[2].round(0).tolist()) for a in r[:2]],flush=True)
