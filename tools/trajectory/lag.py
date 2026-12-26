import numpy as np,json
from scipy.interpolate import UnivariateSpline as US
A=np.array([(5,7.5),(17,20.8),(31,33.9),(41,45.3),(61,65.0),(67,71.9),(71,75.8),(76,80.3),(86,91.4),(93,97.8),(95,100.9),(102,107.8),(106,112.5),(112,117.5),(133,140.3),(136,143.3),(144,151.8),(146,153.9),(153,160.9),(160,168.1),(165,172.8),(174,182.8),(182,190.6),(184,193.1),(197,205.8),(201,210.7),(205,215.0),(211,220.7),(220,229.7),(224,233.7)])
p=np.polyfit(A[:,0],A[:,1],1)
for _ in range(3):
    e=A[:,1]-np.polyval(p,A[:,0]);k=abs(e)<1.6;p=np.polyfit(A[k,0],A[k,1],1)
e=A[:,1]-np.polyval(p,A[:,0]);print('pelicula = %.3f + %.4f*T'%(p[1],p[0]),'residuo sd',e.std().round(2),'max',abs(e).max().round(2),A[~k].tolist())
json.dump([p[1],p[0]],open('lag.json','w'))
Z=np.load('terr.npz');h2=Z['h2'];D=int(Z['D']);t=json.load(open('traj2.json'))
K=np.array([a for a,_ in t['tr']['x'] if 74<=a<=190]);P=np.array([[v for a,v in t['tr'][n] if 74<=a<=190] for n in 'xyz']).T
s=[US(K,P[:,i],k=4,s=0) for i in range(3)]
H=lambda x,z:float(h2[int(round(z/2+D)),int(round(x/2+D))])
print(' T  canto(ft,ft/s) | corregido: alt s/suelo, avance | sin corregir')
for T,a,v in((71,600,0),(76,540,0),(86,400,58),(93,350,0),(95,330,0),(106,300,47),(127,250,19),(136,220,13),(143,0,11),(144,200,0),(151,160,0),(153,0,9),(160,120,0),(165,100,9),(174,75,6)):
    o=[]
    for tf,sc in((np.polyval(p,T),p[0]),(T,1)):
        x,y,z=[float(q(tf)) for q in s];vx,vz=float(s[0].derivative()(tf)),float(s[2].derivative()(tf));o+=[round((y-H(x,z))/.3048),round(np.hypot(vx,vz)*sc/.3048,1)]
    print(T,a or '-',v or '-','|',o[:2],'|',o[2:])
