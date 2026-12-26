import numpy as np,subprocess
# SLDEM2015: 15360 filas x 23040 columnas float32 LE, km; lat 30->0, lon 0->45
W=23040;lat,lon=0.67416,23.47314;r=int((30-lat)*512);c=int(lon*512);n=80
u='https://imbrium.mit.edu/DATA/SLDEM2015/TILES/FLOAT_IMG/SLDEM2015_512_00N_30N_000_045_FLOAT.IMG'
a=(r-n)*W*4;b=min(15360,r+n)*W*4-1
subprocess.run(['curl','-sL','-m','300','-r',f'{a}-{b}',u,'-o','sl.bin','-w','%{http_code} %{size_download}\n'],check=True)
z=np.fromfile('sl.bin','<f4').reshape(-1,W)[:,c-n:c+n]*1000;np.save('sl',z);print(r,c,z.shape,z[n,n],z.min(),z.max())
