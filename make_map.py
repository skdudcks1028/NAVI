# 동선 지도 (폰에서 읽히는 큰 글씨). 사용: python3 make_map.py d/1jo.txt d/1jo.jpg
import sys,zlib,base64,json,math,io,subprocess,glob
from concurrent.futures import ThreadPoolExecutor
from PIL import Image,ImageDraw,ImageFont
src,out=sys.argv[1:3]
s=open(src).read().strip()[1:];J=json.loads(zlib.decompress(base64.urlsafe_b64decode(s+'='*(-len(s)%4)),-15))
S=[r for r in J['s'] if r[5] is not None and (len(r)<8 or r[7]!='x')]
def get(u):
    for _ in range(4):
        r=subprocess.run(['curl','-sf','--max-time','30','-A','NAVI-route-map/1.0',u],capture_output=True)
        if r.returncode==0:return r.stdout
    raise SystemExit('실패 '+u)
near=[r for r in S if 37.47<r[5]<37.535 and 126.99<r[6]<127.075]
Z=15;W=1500
def px(la,lo,z=Z):
    n=256*2**z;return (lo+180)/360*n,(1-math.asinh(math.tan(math.radians(la)))/math.pi)/2*n
P=[px(r[5],r[6]) for r in near]
x0,x1=min(p[0] for p in P),max(p[0] for p in P);y0,y1=min(p[1] for p in P),max(p[1] for p in P)
r=json.loads(get('https://router.project-osrm.org/route/v1/driving/'+';'.join(f'{a[6]},{a[5]}' for a in S)+'?overview=full&geometries=geojson'))
R=[px(b,a) for a,b in r['routes'][0]['geometry']['coordinates']]
i0,i1=[min(range(len(R)),key=lambda i:math.dist(R[i],p)) for p in(P[0],P[-1])]   # 강남 안에서 도는 길은 잘리지 않게
for x,y in R[min(i0,i1):max(i0,i1)+1]:x0=min(x0,x);x1=max(x1,x);y0=min(y0,y);y1=max(y1,y)
mx=(x1-x0)*.16+30;my=(y1-y0)*.08+30;x0-=mx;x1+=mx;y0-=my;y1+=my
h=y1-y0;w=x1-x0
if h>w*1.25:d=(h/1.25-w)/2;x0-=d;x1+=d
if h<w*.9:d=(w*.9-h)/2;y0-=d;y1+=d
k=W/(x1-x0);H=int((y1-y0)*k);tz=16 if k>1.5 else 15;q=2**(tz-Z)
tx0,ty0=int(x0*q//256),int(y0*q//256);tx1,ty1=int(x1*q//256),int(y1*q//256)
T=[(x,y) for x in range(tx0,tx1+1) for y in range(ty0,ty1+1)]
im=Image.new('RGB',((tx1-tx0+1)*256,(ty1-ty0+1)*256))
with ThreadPoolExecutor(4) as e:
    for (x,y),b in zip(T,e.map(lambda t:get(f'https://tile.openstreetmap.org/{tz}/{t[0]}/{t[1]}.png'),T)):im.paste(Image.open(io.BytesIO(b)).convert('RGB'),((x-tx0)*256,(y-ty0)*256))
im=im.crop((int(x0*q-tx0*256),int(y0*q-ty0*256),int(x1*q-tx0*256),int(y1*q-ty0*256))).resize((W,H),Image.LANCZOS)
im=Image.blend(im,Image.new('RGB',im.size,'#F4F6F8'),.38);d=ImageDraw.Draw(im)
L=[((x-x0)*k,(y-y0)*k) for x,y in R]
d.line(L,fill='#FFFFFF',width=19,joint='curve');d.line(L,fill='#E8590C',width=12,joint='curve')
acc=150
for a,b in zip(L,L[1:]):
    n=math.dist(a,b);acc+=n
    if acc>230 and n>14 and 0<a[0]<W and 0<a[1]<H:
        acc=0;t=math.atan2(b[1]-a[1],b[0]-a[0]);cx,cy=(a[0]+b[0])/2,(a[1]+b[1])/2
        d.polygon([(cx+math.cos(t+u)*13,cy+math.sin(t+u)*13) for u in(0,2.4,-2.4)],fill='#5B2100')
fp=[f for f in glob.glob('/usr/share/fonts/**/NotoSansCJK-Bold.ttc',recursive=True)][0]
F=lambda z:ImageFont.truetype(fp,z,index=1)
G,N=F(38),F(38)
used=[];pts=[]
for a in near:
    x,y=px(a[5],a[6]);x=(x-x0)*k;y=(y-y0)*k
    t=a[0];w=d.textlength(t,font=N)+26;pts.append([a,x,y,w])
# 핀끼리 겹치면 살짝 밀기
for _ in range(60):
    for i in range(len(pts)):
        for j in range(i):
            A,B=pts[i],pts[j];ox=(A[3]+B[3])/2+4-abs(A[1]-B[1]);oy=58-abs(A[2]-B[2])
            if ox>0 and oy>0:
                g=oy/2+.5;sg=1 if A[2]>=B[2] else -1;A[2]+=g*sg;B[2]-=g*sg
pins=[(x-w/2,y-27,x+w/2,y+27) for a,x,y,w in pts]
hit=lambda b,o:max(0,min(b[2],o[2])-max(b[0],o[0]))*max(0,min(b[3],o[3])-max(b[1],o[1]))
for (a,x,y,w),pb in zip(pts,pins):
    ls=[n.strip().replace('_',' ') for n in a[1].split(' / ')];tw=max(d.textlength(l,font=G) for l in ls)+20;th=len(ls)*46+12;best=None
    for gap in(8,40,80):
        for bx,by in((pb[2]+gap,y-th/2),(pb[0]-gap-tw,y-th/2),(x-tw/2,pb[3]+gap),(x-tw/2,pb[1]-gap-th),(pb[2]+gap,pb[3]),(pb[0]-gap-tw,pb[3]),(pb[2]+gap,pb[1]-th),(pb[0]-gap-tw,pb[1]-th)):
            b=(bx,by,bx+tw,by+th);c=sum(hit(b,o) for o in used+pins)*10+gap*30+(9e6 if bx<4 or by<4 or bx+tw>W-4 or by+th>H-4 else 0)+sum(60 for p in L if b[0]<p[0]<b[2] and b[1]<p[1]<b[3])
            if best is None or c<best[0]:best=(c,b)
    b=best[1];used.append(b)
    if math.dist(((b[0]+b[2])/2,(b[1]+b[3])/2),(x,y))>tw/2+w/2+30:d.line([(x,y),((b[0]+b[2])/2,(b[1]+b[3])/2)],fill='#14171C',width=3)
    d.rounded_rectangle(b,8,fill='white',outline='#14171C',width=2)
    for i,l in enumerate(ls):d.text((b[0]+10,b[1]+2+i*46),l,font=G,fill='#14171C')
for (a,x,y,w),pb in zip(pts,pins):
    c='#1747C9' if a[0]=='합류' else '#C2410C' if a[2] not in('회수','수거') else '#1E7448'
    d.rounded_rectangle(pb,10,fill=c,outline='white',width=4);d.text((x,y-3),a[0],font=N,fill='white',anchor='mm')
c='© OpenStreetMap contributors';d.rectangle((W-420,H-36,W,H),fill='white');d.text((W-410,H-36),c,font=F(24),fill='#333')
im.save(out,quality=72,progressive=True,optimize=True);print(out,im.size)
