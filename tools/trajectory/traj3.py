import json
src=open('traj2.py').read();exec(src[:src.index("exec(src[src.index(\"i0=0")])
a0,b0=json.load(open('lag.json'));o=lambda k:(np.asarray(k,float)-a0)/b0
KO=o(K);v0=np.polyfit(KO[:5],L[:5],1)[0]
fw=lambda t:np.interp(t,[13,24,37,61,76],np.array([250,190,130,87,72])*.3048);ft=lambda t:np.interp(t,[13,24,37,61,67,71,76],np.array([3000,2000,1000,750,700,600,540])*.3048)
T0=KO[0];k0=-v0[0]/fw(T0);x,z=L[0,0],L[0,2];yo=L[0,1]-ft(T0);print('inicio',T0,v0,k0,yo);pre=[];t=T0
while t>8:
    t-=2;s=1+(k0-1)*np.clip((t-36)/33,0,1);x+=fw(t+1)*s*2;z+=v0[2]*-2*fw(t+1)/fw(T0);pre.append([t,x,ft(t)+yo*np.clip((t-36)/33,0,1),z])
pre=[q for i,q in enumerate(pre) if i%3==2][::-1];R={n:[] for n in 'xyz'}
for q in pre:
    for j,n in enumerate('xyz'):R[n].append([round(q[0],1),round(q[j+1],1)])
for k,kf,l in zip(KO,K,L):
    if kf%4==2 or kf==K[-1]:
        for j,n in enumerate('xyz'):R[n].append([round(float(k),1),round(float(l[j]),2)])
xl,yl,zl=L[-1]
R['x']+=[[t,round(xl*f,2)] for t,f in((190,.66),(198,.44),(206,.23),(213,.08),(220.5,0),(260,0))]
R['z']+=[[t,round(zl*f,2)] for t,f in((190,.88),(198,.68),(206,.42),(213,.17),(220.5,0),(260,0))]
R['y']+=[[197,12.2],[201,9.1],[205,6.1],[219.6,1.7],[222.5,0],[260,0]]
d=json.load(open('traj2.json'));te=round(float(o(190)),1)
tail={n:[[te if t==190 else t,v] for t,v in q] for n,q in d['tail'].items()}
json.dump({'tr':R,'ang':d['ang'],'tail':tail,'lag':[round(a0,3),round(b0,4)],'te':te},open('traj3.json','w'));print(te,R['x'][:3],R['y'][-8:])
