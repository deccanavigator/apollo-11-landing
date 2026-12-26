import numpy as np,json
exec(open('att.py').read().split("for ph in np.radians(range")[0])
M=mount(np.radians(-8));z=np.load('fine.npz');a,b=z['a'],z['b'][::-1]
T=b[:,0];dip=np.degrees(np.sqrt(2*np.interp(T,[13,24,37,61,74],[930,625,315,235,180])/1737400));h=b[:,5]+dip
k=np.isfinite(h)&((T<41.2)|((T>50)&(T<54)));off=np.interp(T,np.r_[T[k],74],np.r_[(h-b[:,2])[k],0]);dn=b[:,2]+off
r=b[:,3].copy();kr=k&(T<41.2);r[kr]=.5*r[kr]+.5*b[kr,6]
TT=np.r_[T,a[:,0]];C=np.vstack([np.c_[b[:,1],dn,r],a[:,1:4]])
E=np.array([eul(Rcam(*c)@M) for c in C]);E[:,0]=np.degrees(np.unwrap(np.radians(E[:,0])))
from scipy.signal import medfilt
W=E.copy()
for i in range(3):
    md=medfilt(E[:,i],5);W[:,i]=np.where(abs(E[:,i]-md)>2.2,md,E[:,i]);W[:,i]=np.convolve(np.pad(W[:,i],1,'edge'),[.2,.6,.2],'valid')
for t in range(14,191,4):
    i=int(np.argmin(abs(TT-t)));print(t,W[i].round(1).tolist(),end='  ')
print();print('velocidad max giro grados/s',np.abs(np.diff(W,axis=0)*2).max(0).round(1))
np.savez('W.npz',T=TT,W=W)
