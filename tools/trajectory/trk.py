from fit import *;from multiprocessing import Pool
p0=np.array([150.57,68.72,-11.37,276.59,53.73,6.31])
def cal(f):return f,opt(140,p0,[3,2,3,2,2,2],n=180,sig=12,it=40,f=f)[1],opt(140,p0,[3,2,3,2,2,2],n=180,sig=12,it=40,f=f)[0]
def run(dr):
    res={140.:(p0,.23)};T=140.;bad=0
    while 20<T<216 and bad<5:
        T+=dr*2.;ks=sorted(res,key=lambda a:abs(a-T))[:4];P=np.array([res[k][0] for k in ks]);
        if len(ks)>=3:
            q=np.polyfit(np.array(ks)-T,P,1);g=q[1]
        else:g=P[0]+np.array([-6.5*dr*2,-1*dr*2,0,0,0,0]) if len(ks)==1 else 2*P[0]-P[1]
        c=[]
        for s in range(3):c.append(opt(T,g,[4+abs(g[1])*.05,3,3+abs(g[1])*.03,2.5,3,2.5],n=130,sig=9,pop=26,it=32,seed=s+1))
        c.sort(key=lambda a:a[1]);p,f=c[0]
        if f>.62:
            bad+=1;print(T,'MAL',round(f,2),p.round(1),flush=True);continue
        bad=0;res[T]=(p,f);print(T,round(f,3),p.round(2),flush=True)
    return res
if __name__=='__main__':
    with Pool(2) as P:
        for r in P.map(cal,[540,552,565,578,592]):print(r[0],round(r[1],4),r[2].round(2))
        a,b=P.map(run,[-1,1])
    a.update(b);json.dump({str(k):[*map(float,v[0]),float(v[1])] for k,v in sorted(a.items())},open('trk.json','w'))
