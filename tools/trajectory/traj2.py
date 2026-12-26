import json,re
src=open('traj.py').read()
exec(src[:src.index("print('K x y z")])
z=np.load('W.npz');WT,WA=z['T'],z['W'];At=lambda k:np.array([np.interp(k,WT,WA[:,i]) for i in range(3)])
c0=np.array([0,3.2,0]);L=np.array([p-rot(*At(k))@(off-c0)-c0 for p,k in zip(P,K)])
for i,s in((0,.2),(1,.2),(2,.2)):L[:,i]=US(K,L[:,i],k=5,s=len(K)*s**2)(K)
A=np.array([At(k) for k in K])
exec(src[src.index("i0=0;v0"):src.index("an={n:[]")])
g=np.arange(13,190.01,.5);a=np.array([At(k) for k in g]);e=a[-1].round(1).tolist()
tail={'yaw':[[190,e[0]],[198,-80],[206,-76],[216,-75],[222.5,-77],[260,-77]],'pit':[[190,e[1]],[200,3],[212,2],[222.5,0],[260,0]],'roll':[[190,e[2]],[198,.8],[208,-1],[222.5,0],[260,0]]}
json.dump({'tr':rows,'ang':{n:a[:,j].round(1).tolist() for j,n in enumerate(('yaw','pit','roll'))},'tail':tail},open('traj2.json','w'))
