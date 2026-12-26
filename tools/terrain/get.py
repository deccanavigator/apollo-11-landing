import os,rasterio,numpy as np
from rasterio.windows import Window
os.environ.update(GDAL_DISABLE_READDIR_ON_OPEN='EMPTY_DIR',CPL_VSIL_CURL_ALLOWED_EXTENSIONS='.TIF',GDAL_HTTP_TIMEOUT='60',GDAL_HTTP_MAX_RETRY='3')
B='/vsicurl/https://pds.lroc.im-ldi.com/data/LRO-L-LROC-5-RDR-V1.0/LROLRC_2001/'
lat,lon=0.67416,23.47314;R=1737400;k=np.pi/180*R
for n,u,rad in [('dtm','DATA/SDP/NAC_DTM/APOLLO11/NAC_DTM_APOLLO11.TIF',4200),('o1','EXTRAS/BROWSE/NAC_DTM/APOLLO11/NAC_DTM_APOLLO11_M150361817_50CM.TIF',820),('o2','EXTRAS/BROWSE/NAC_DTM/APOLLO11/NAC_DTM_APOLLO11_M150368601_50CM.TIF',820)]:
    with rasterio.open(B+u) as d:
        print(n,d.shape,d.transform,d.block_shapes,d.dtypes,d.nodata,d.crs.to_wkt()[:900] if n=='dtm' else '',d.bounds)
        p=d.crs.to_dict();x=lon*k*np.cos(np.radians(p.get('lat_ts',0)));x=(lon-p.get('lon_0',0))*k*np.cos(np.radians(p.get('lat_ts',0)));y=lat*k
        r,c=d.index(x,y);s=abs(d.transform.a);m=int(rad/s);print('px',r,c,s)
        w=Window(c-m,r-m,2*m,2*m);a=d.read(1,window=w,boundless=True,fill_value=d.nodata if d.nodata is not None else 0);np.save(n,a);print(a.shape,a.dtype,a[m,m],np.percentile(a,[1,50,99]))
