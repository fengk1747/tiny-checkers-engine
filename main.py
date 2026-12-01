import json as j,os,sys,urllib.request as u
U=os.environ.get("MAKEFUN_ENV_URL")or sys.exit("no env")
F="abcdefgh"
S=[];G=[]
for i in range(32):
 r,f=i//4,(i%4)*2+(i//4&1);s=[];g=[]
 for dr,df in((1,-1),(1,1),(-1,-1),(-1,1)):
  a,b=r+dr,f+df
  if 0<=a<8 and 0<=b<8:
   m=a*4+(b-(a&1))//2;s.append((m,dr))
   c,d=a+dr,b+df
   if 0<=c<8 and 0<=d<8:g.append((m,c*4+(d-(c&1))//2,dr))
 S.append(s);G.append(g)
BUD=30000
N=0
TT={}
class X(Exception):pass
def ev(b):
 t=0
 for i,p in enumerate(b):
  if p==1:t+=100+(i//4)*3+(i%4 in(1,2))
  elif p==2:t+=300+(i%4 in(1,2))*2
  elif p==-1:t-=100+(7-i//4)*3+(i%4 in(1,2))
  elif p==-2:t-=300+(i%4 in(1,2))*2
 return t
def jp(b,i,p,s,pa,ca,out):
 f=0
 for m,l,dr in G[i]:
  if (p*p==4 or dr*s>0) and b[m]*s<0 and b[l]==0:
   f=1;c=b[:];c[m]=0;c[l]=p;c[i]=0
   if p==1 and l>27 or p==-1 and l<4:out.append((pa+(l,),ca+(m,)))
   else:jp(c,l,p,s,pa+(l,),ca+(m,),out)
 if not f and len(pa)>1:out.append((pa,ca))
def gen(b,s):
 o=[]
 for i,p in enumerate(b):
  if p*s>0:jp(b,i,p,s,(i,),(),o)
 if o:return o
 for i,p in enumerate(b):
  if p*s>0:
   for m,dr in S[i]:
    if b[m]==0 and(p*p==4 or dr*s>0):o.append(((i,m),()))
 return o
def ap(b,mv):
 pa,ca=mv;c=b[:];p=c[pa[0]];c[pa[0]]=0
 for m in ca:c[m]=0
 if p==1 and pa[-1]>27:p=2
 elif p==-1 and pa[-1]<4:p=-2
 c[pa[-1]]=p
 return c
def ab(b,s,d,a,be):
 global N
 N+=1
 if N>BUD:raise X
 ms=gen(b,s)
 if not ms:return-10000-d
 if d<=0 and(not ms[0][1]or d<=-5):return s*ev(b)
 e=None
 if d>0:
  k=bytes([x+2 for x in b])+(b"\1"if s>0 else b"\0")
  e=TT.get(k)
  if e and e[0]>=d:
   if e[2]==0:return e[1]
   if e[2]==1 and e[1]>=be:return e[1]
   if e[2]==2 and e[1]<=a:return e[1]
 if e and e[3] in ms:ms=[e[3]]+[m for m in ms if m!=e[3]]
 elif ms[0][1]:ms.sort(key=lambda m:-len(m[1]))
 ao=a;bs=-10**9;bm=None
 for mv in ms:
  v=-ab(ap(b,mv),-s,d-1,-be,-a)
  if v>bs:bs=v;bm=mv
  if v>a:a=v
  if a>=be:break
 if d>0:TT[k]=(d,bs,1 if bs>=be else 2 if bs<=ao else 0,bm)
 return bs
def srch(b,s,ms):
 global N
 N=0
 if len(TT)>250000:TT.clear()
 best=ms[0]
 for d in range(1,13):
  try:
   a=-10**9;cur=best
   for mv in [best]+[m for m in ms if m!=best]:
    v=-ab(ap(b,mv),-s,d-1,-10**9,-a)
    if v>a:a=v;cur=mv
   best=cur
  except X:
   break
 return best
def post(p,y):
 q=u.Request(U+p,data=j.dumps(y).encode(),headers={"Content-Type":"application/json"})
 with u.urlopen(q) as r:return j.load(r)
def parse(p):
 f=p.split();b=[0]*32
 for i,c in enumerate(f[0]):b[i]={'b':1,'B':2,'w':-1,'W':-2}.get(c,0)
 return b,1 if f[1]=='b' else-1
def nm(i):
 r,f=i//4,(i%4)*2+(i//4&1)
 return F[f]+str(r+1)
def st(mv):return"".join(nm(i)for i in mv[0])
def main():
 while True:
  g=post("/game",{})
  if g.get("status")=="done":
   print("done",g.get("wins"),g.get("draws"),g.get("losses"),file=sys.stderr);return
  while g.get("status")=="your_move":
   b,s=parse(g["position"]);ms=gen(b,s)
   mv=ms[0]if len(ms)==1 else srch(b,s,ms)
   t=st(mv)
   if t not in g["legal_moves"]:t=g["legal_moves"][0]
   g=post("/move",{"game":g["game"],"move":t})
  print("game",g.get("game"),g.get("outcome"),g.get("reason"),file=sys.stderr)
if __name__=="__main__":main()
