import numpy as np,cv2,json
from scipy.ndimage import map_coordinates as mc,gaussian_filter as gf,maximum_filter
d=np.load('dtm.npy').astype('f8');d[d<-1e30]=np.nan;D=d.shape[0]//2
o=[np.load(n+'.npy').astype('f4') for n in('o1','o2')];O=o[0].shape[0]//2;im=(o[0]+o[1])/2
# --- composicion a 0,5 m en x -600..1100 (este), z -800..800 (sur); foto solo hasta +820
n=3280;ii=(np.arange(n)-O)*.5
X,Z=np.meshgrid(ii,ii)
df=np.where(np.isfinite(d),d,np.nanmedian(d))
base=mc(df,[Z/2+D,X/2+D],order=3).astype('f4')
# tapar el modulo, su sombra y el instrumental
mask=np.zeros((n,n),'u1');
def ell(x,z,a,b): cv2.ellipse(mask,(int(O+x*2),int(O+z*2)),(int(a*2),int(b*2)),0,0,360,1,-1)
ell(4,0,11,6);ell(-1,22,3,3);ell(2,29,3,3)
I=cv2.inpaint(np.clip(im,0,255).astype('u1'),mask,5,cv2.INPAINT_TELEA).astype('f4')
bm=(gf(mask.astype('f4'),3)>.01).astype('f4');hole=np.zeros_like(bm);
# relieve sin el modulo: suavizado local
sm=gf(base*(1-bm),12)/np.maximum(gf(1-bm,12),1e-3);w=gf(bm,3);base=base*(1-w)+sm*w
# --- calibrar brillo<->pendiente (Sol desde el oeste) en la banda comun
bp=lambda a,s1,s2:gf(a,s1)-gf(a,s2)
sx=np.gradient(base,.5,axis=1);A=bp(I,8,40)[200:-200,200:2900];S=bp(sx,8,40)[200:-200,200:2900];ok=(I[200:-200,200:2900]>40)&(I[200:-200,200:2900]<245)
k=(A[ok]*S[ok]).sum()/(A[ok]**2).sum();c=np.corrcoef(A[ok],S[ok])[0,1];k2=S[ok].std()/A[ok].std()*np.sign(c);print('pend/brillo',k,k2,'corr',c)
# --- detalle por fotoclinometria: integra la pendiente en x, solo longitudes < ~14 m
s=np.clip((I-gf(I,14))*(k2),-.6,.6);F=np.fft.fft2(s);fx=np.fft.fftfreq(n,.5)[None,:]*2*np.pi;fy=np.fft.fftfreq(n,.5)[:,None]*2*np.pi
q=np.hypot(fx,fy);hp=1-np.exp(-(q/(2*np.pi/16))**4);lp=np.exp(-(q/(2*np.pi/1.3))**4)
det=np.fft.ifft2(F*(-1j*fx)/(fx**2+.12*fy**2+1e-3)*hp*lp).real.astype('f4');det[~np.isfinite(det)]=0
print('detalle sd',det.std(),np.percentile(det,[.1,1,99,99.9]))
# quitar del DTM la misma banda para no sumarla dos veces
det*=(1-w);full=gf(base,2.2)+det;ref=float(full[O,O]);full-=ref
np.save('full',full)
def enc(name,z,step):
    q=np.clip(np.round(z/step)+32768,0,65535).astype('u4');cv2.imwrite(name,np.dstack([np.zeros_like(q),q&255,q>>8]).astype('u1'));print(name,z.min(),z.max())
N=1024
# medio: 1,5 m, centro (200,0)
c1=(np.arange(N)-N/2)*1.5;xm,zm=np.meshgrid(c1+200,c1)
fs=gf(full,1.3);mid=mc(fs,[zm*2+O,np.minimum(xm*2+O,n-2)],order=1);dt=mc(df-ref,[zm/2+D,xm/2+D],order=1);t=np.clip((xm-700)/90,0,1);mid=mid*(1-t)+dt*t
enc('relieve-medio.png',mid,.005)
# cerca: 0,4 m, centro (15,15), diferencia respecto al medio
M=512;c2=(np.arange(M)-M/2)*.4;xc,zc=np.meshgrid(c2+15,c2+15)
near=mc(full,[zc*2+O,xc*2+O],order=3)-mc(mid,[zc/1.5+N/2,(xc-200)/1.5+N/2],order=1);enc('relieve-cerca.png',near,.0005)
# lejos: 8 m; LROC donde hay, SLDEM2015 en el resto
sl=gf(np.load('sl.npy').astype('f8'),1.7);km=np.pi/180*1737400/512;fr=(30-.67416)*512-int((30-.67416)*512);fc=23.47314*512-int(23.47314*512)
c0=(np.arange(N)-N/2)*8;x0,z0=np.meshgrid(c0,c0);s0=mc(sl,[z0/km+80+fr-.5,x0/km+80+fc-.5],order=3)
val=np.isfinite(d);dv=np.where(val,d,0);g=gf(dv,1.6)/np.maximum(gf(val.astype('f8'),1.6),1e-6)
dl=mc(g,[np.clip(z0/2+D,0,2*D-1),np.clip(x0/2+D,0,2*D-1)],order=1)
vv=mc(val.astype('f4'),[z0/2+D,x0/2+D],order=0,cval=0)
dist=cv2.distanceTransform((vv>.5).astype('u1'),cv2.DIST_L2,5)*8;wt=np.clip((dist-24)/200,0,1);wt=wt*wt*(3-2*wt)
off=np.median((dl-s0)[wt>.9]);print('desfase LROC-SLDEM',off,(dl-s0)[wt>.9].std())
far=(dl*wt+(s0+off)*(1-wt))-ref;enc('relieve-lejos.png',far,.02)
# --- rocas: claro al oeste, oscuro al este
mI=gf(I,7);sI=np.sqrt(gf((I-mI)**2,14));f=gf(I,.7);br=(f-mI)/(sI+5);dk=(mI-np.minimum(np.roll(f,-2,1),np.roll(f,-3,1)))/(sI+5);lf=np.roll(f,3,1)
e=(f-np.minimum(np.roll(f,-2,1),np.roll(f,-3,1)));pk=(br>1.0)&(dk>1.6)&(lf-mI>-.6*(sI+5))&(e==maximum_filter(e,9))&(e>38);pk[:12]=pk[-12:]=0;pk[:,:12]=pk[:,-12:]=0;pk&=~(bm>0)
zz,xx=np.where(pk);rk=[[round(float(ii[a]),1),round(float(ii[b]),1),round(float(np.clip(.35+(e[b,a]-38)/95,.35,2.2)),2)] for b,a in zip(zz,xx) if -560<ii[a]<815 and abs(ii[b])<760]
print('rocas',len(rk),'cerca de West',sum(np.hypot(r[0]-530,r[1]-112)<260 for r in rk));json.dump(rk,open('rocas.json','w'),separators=(',',':'))
V=cv2.cvtColor(I[O:O+450,O+700:O+1300].astype('u1'),cv2.COLOR_GRAY2BGR);V=cv2.resize(V,None,fx=3,fy=3)
for r in rk: cv2.circle(V,(int((O+r[0]*2-O-700)*3),int((r[1]*2)*3)),7,(0,200,255),1)
cv2.imwrite('rk.jpg',V)
# mapa
a=im[O-560:O+700,O-600:O+1640];a=cv2.resize(a,(1680,945),interpolation=cv2.INTER_AREA);cv2.imwrite('mapa.jpg',np.clip(a*.92,0,255),[cv2.IMWRITE_JPEG_QUALITY,82])
sh=lambda z,p:np.clip(110+np.gradient(z,p,axis=1)*330,0,255).astype('u1')
v=cv2.resize(sh(full[O-300:O+300,O-300:O+300],.5),(900,900));u=cv2.resize(I[O-300:O+300,O-300:O+300],(900,900)).astype('u1');cv2.imwrite('chk.png',np.vstack([np.hstack([u,v]),np.hstack([cv2.resize(sh(mid,1.5),(900,900)),cv2.resize(np.clip(110+np.gradient(far,8,axis=1)*900,0,255).astype('u1'),(900,900))])]))
y,x=np.unravel_index(np.argmin(np.where(np.hypot(xm-530,zm-112)<150,mid,99)),mid.shape);print('fondo West',xm[y,x],zm[y,x],mid[y,x])
