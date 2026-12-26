import numpy as np,json
exec(open('att.py').read().split("for ph in np.radians(range")[0])
M=mount(np.radians(-8));E=np.array([eul(r@M) for r in R]);E[:,0]=np.unwrap(np.radians(E[:,0]))*180/np.pi
g=K<=176; w=np.where(g,1,.15)
es=[US(K,E[:,i],w=w,k=3,s=len(K)*s**2) for i,s in((0,.9),(1,1.),(2,.9))]
off=np.array([-.62,5.4,1.45]);P=np.array([sp[i](K) for i in range(3)]).T
def rot(y,p,r):
    y,p,r=np.radians([y,p,r]);cy,sy,cp,spp,cr,sr=np.cos(y),np.sin(y),np.cos(p),np.sin(p),np.cos(r),np.sin(r)
    Ry=np.array([[cy,0,sy],[0,1,0],[-sy,0,cy]]);a=-p;Rx=np.array([[1,0,0],[0,np.cos(a),-np.sin(a)],[0,np.sin(a),np.cos(a)]]);Rz=np.array([[cr,-sr,0],[sr,cr,0],[0,0,1]]);return Ry@Rx@Rz
A=np.array([[float(e(k)) for e in es] for k in K]);L=np.array([p-rot(*a)@off for p,a in zip(P,A)])
print('K x y z yaw pit roll');
for k,l,a in list(zip(K,L,A))[::4]:print(k,l.round(1),a.round(1))
i0=0;v0=np.polyfit(K[:5],L[:5],1)[0];v1=np.polyfit(K[-5:],L[-5:],1)[0];print('v74',v0,'v190',v1)
fw=lambda t:np.interp(t,[13,24,37,61,76],np.array([250,190,130,82,66])*.3048);ft=lambda t:np.interp(t,[13,24,37,61,67,71,76],np.array([3000,2000,1000,750,700,600,540])*.3048)
k0=-v0[0]/fw(74);pre=[];x=L[0,0];z=L[0,2];T=74.;yo=L[0,1]-ft(74)
for t in np.arange(72,10,-2.):
    s=1+(k0-1)*np.clip((t-40)/34,0,1);x+=fw(t+1)*s*2;z+=v0[2]*-2*fw(t+1)/fw(74);pre.append([t,x,ft(t)+yo*np.clip((t-40)/34,0,1),z])
pre=pre[::-1];sel=[i for i in range(len(pre)) if i%3==0]
rows={'x':[],'y':[],'z':[]}
for i in sel:
    for j,n in enumerate('xyz'):rows[n].append([pre[i][0],round(pre[i][j+1],1)])
for k,l in zip(K,L):
    if k%4==2 or k==K[-1]:
        for j,n in enumerate('xyz'):rows[n].append([float(k),round(float(l[j]),2)])
last=K[-1];xl,yl,zl=L[-1];print('fin',last,L[-1])
rows['x']+=[[198,round(xl*.62,2)],[206,round(xl*.33,2)],[214,round(xl*.1,2)],[222.5,0],[260,0]]
rows['z']+=[[198,round(zl*.78,2)],[206,round(zl*.5,2)],[214,round(zl*.21,2)],[222.5,0],[260,0]]
rows['y']+=[[197,12.2],[201,9.1],[205,6.1],[220,1.7],[222.5,0],[260,0]]
an={n:[] for n in('yaw','pit','roll')};d={'yaw':[(192,None),(198,-80),(206,-76),(216,-75),(222.5,-77),(260,-77)],'pit':[(200,3),(212,2),(222.5,0),(260,0)],'roll':[(198,.8),(208,-1),(222.5,0),(260,0)]}
q={'pit':[[13,40],[37,26],[55,19]],'roll':[[13,0],[60,0]],'yaw':[[13,round(A[2,0],1)],[60,round(A[2,0],1)]]}
for j,n in enumerate(('yaw','pit','roll')):
    r=q[n]+[[float(k),round(float(a[j]),2)] for k,a in zip(K,A) if 76<=k<=186 and k%4==0]
    an[n]=r+[list(v) for v in d[n] if v[1] is not None]
RM=M.T   # camara -> nave: ejes de camara expresados en la nave
json.dump({**rows,**an,'cam':np.round(RM,5).tolist()},open('traj.json','w'),separators=(',',':'));print(len(open('traj.json').read()));print(RM.round(3));
