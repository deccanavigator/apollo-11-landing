import json,numpy as np
from scipy.interpolate import UnivariateSpline as US
t=json.load(open('trk.json'));K=np.array([float(k) for k in t]);V=np.array(list(t.values()));m=(K>=74)&(K<=190)&(V[:,6]<.5);K=K[m];V=V[m]
def Rcam(az,dn,ro):  # columnas: derecha, arriba, adelante en mundo (x este,y arriba,z sur)
    a,d,r=np.radians([az,dn,ro]);cr,sr=np.cos(r),np.sin(r)
    out=[]
    for X0,Y0,W0 in np.eye(3):
        X=X0*cr-Y0*sr;Y=X0*sr+Y0*cr;Y2=Y*np.cos(d)-W0*np.sin(d);W2=Y*np.sin(d)+W0*np.cos(d)
        out.append([W2*np.sin(a)+X*np.cos(a),Y2,-W2*np.cos(a)+X*np.sin(a)])
    return np.array(out).T
sp=[US(K,V[:,i],k=5,s=len(K)*s**2) for i,s in((0,.5),(1,.6),(2,.45))]
acc=np.stack([q.derivative(2)(K) for q in sp],1);acc[:,1]+=1.62;up=acc/np.linalg.norm(acc,axis=1)[:,None]
R=[Rcam(*v[3:6]) for v in V];uc=np.array([r.T@u for r,u in zip(R,up)]);ok=(K>84)&(K<174);u=np.median(uc[ok],0);u/=np.linalg.norm(u);print('eje de la nave en camara',u,'dispersion',np.degrees(np.arccos(np.clip(uc[ok]@u,-1,1))).round(1))
best=None
# giro restante sobre el eje: rumbo final 257 cuando la camara miraba a ~261
def mount(phi):
    f=np.array([0,0,1.])-u*u[2];f/=np.linalg.norm(f);s=np.cross(u,f);f2=f*np.cos(phi)+s*np.sin(phi)  # adelante de la nave en camara
    x=-np.cross(u,f2);return np.stack([x,u,f2],1)     # columnas x(babor),y,z de la nave en camara
def eul(M):  # M columnas ejes nave en mundo; R=Ry(yaw)Rx(-pit)Rz(roll)
    f=M[:,2];pit=np.arcsin(f[1]);yaw=np.arctan2(f[0],f[2]);roll=np.arctan2(M[1,0],M[1,1]);return np.degrees([yaw,pit,roll])
hd=lambda M:(np.degrees(np.arctan2(M[0,2],-M[2,2]))%360)
for ph in np.radians(range(-12,13,4)):
    M=mount(ph);E=np.array([eul(r@M) for r in R]);h=np.array([hd(r@M) for r in R]);print(round(np.degrees(ph)),'rumbo medio',h[ok].mean().round(1),'cab',E[ok,1].mean().round(1),'alab',E[ok,2].mean().round(1),E[ok,2].std().round(1))
np.savez('tk.npz',K=K,V=V,R=np.array(R),u=u)
