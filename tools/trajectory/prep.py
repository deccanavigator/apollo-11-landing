import numpy as np,cv2
from scipy.ndimage import gaussian_filter as gf, map_coordinates as mc
L='../terrain/'
TAN=np.tan(np.radians(10.8));sun=np.array([np.cos(np.radians(10.8)),np.sin(np.radians(10.8))])
def shade(h,p):
    gx=np.gradient(h,p,axis=1);gz=np.gradient(h,p,axis=0)
    mu=(-gx*sun[0]+sun[1])/np.sqrt(1+gx**2+gz**2)
    S=np.empty_like(h);s=np.full(h.shape[0],-1e9)
    for i in range(h.shape[1]-1,-1,-1):
        s=s-p*TAN;S[:,i]=s;s=np.maximum(s,h[:,i])
    lit=np.clip(1-(S-h)/(.1+.05*p),0,1);m=np.maximum(mu,0)*lit
    return (m/(m+.35)).astype('f4')
full=np.load(L+'full.npy').astype('f4')          # 0,5 m, +-820
d=np.load(L+'dtm.npy').astype('f8');d[d<-1e30]=np.nan;D=d.shape[0]//2
import re
ref=None
base=np.where(np.isfinite(d),d,np.nanmedian(d));ref=np.median(base[D-300:D+300,D-300:D+300]-cv2.resize(full,None,fx=.25,fy=.25,interpolation=cv2.INTER_AREA)[410-300:410+300,410-300:410+300]) ;h2=(base-ref).astype('f4')
A=shade(full,.5);B=shade(h2,2.)
A2=cv2.resize(A,(820,820),interpolation=cv2.INTER_AREA);o=D-410;w=np.zeros((820,820),'f4');w[20:-20,20:-20]=1;w=cv2.GaussianBlur(w,(0,0),6);B[o:o+820,o:o+820]=B[o:o+820,o:o+820]*(1-w)+A2*w
np.savez('terr.npz',h2=h2,A=A,B=B,D=D);print(A.mean(),B.mean(),ref)
cap=cv2.VideoCapture('land.avi');fr=[];ts=[];i=0
M=cv2.getRotationMatrix2D((360,360),45,1)
while 1:
    ok,f=cap.read()
    if not ok:break
    if i%15==0: fr.append(cv2.cvtColor(f,cv2.COLOR_BGR2GRAY));ts.append(i/30)
    i+=1
fr=np.array(fr);np.savez('fr.npz',fr=fr,ts=np.array(ts));print(fr.shape)
sel=[int((T+71)*2) for T in(40,60,80,96,104,112,120,130,140,150,158,166)]
cv2.imwrite('sel.jpg',np.vstack([np.hstack([cv2.putText(cv2.resize(fr[k],(480,480)),str(ts[k]-71),(5,20),0,.6,255) for k in sel[r*4:r*4+4]]) for r in range(3)]))
