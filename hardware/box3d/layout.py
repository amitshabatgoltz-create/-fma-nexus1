from PIL import Image, ImageDraw, ImageFont
S=6; Lin,Win,T=150,84,2; pad=90
W=int((Lin+2*T)*S+2*pad); H=int((Win+2*T)*S+2*pad+40)
im=Image.new('RGB',(W,H),'white'); d=ImageDraw.Draw(im)
f=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',15); fs=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',12)
def P(x,y): return (pad+(T+x)*S, pad+(T+Win-y)*S)
def rect(x0,y0,x1,y1,fill,outline,label='',sub='',w=3):
    a=P(x0,y1); b=P(x1,y0); d.rectangle([a,b],fill=fill,outline=outline,width=w)
    cx=(a[0]+b[0])/2; cy=(a[1]+b[1])/2
    if label: d.text((cx,cy-(8 if sub else 0)),label,fill='black',font=f,anchor='mm')
    if sub: d.text((cx,cy+11),sub,fill=(70,70,70),font=fs,anchor='mm')
d.rounded_rectangle([P(-T,Win+T),P(Lin+T,-T)],radius=5*S,outline='black',width=4,fill=(245,245,245))
for x in (38,74,110): rect(x+20,64,x+30,84,(255,240,220),(230,180,120),'','',1)
rect(40,3,91,31,(235,245,255),(150,180,220),'','',1)
rect(36,32,150,39,(235,235,235),(170,170,170),'','wire channel',1)
rect(125,9,150,29,(255,220,150),(200,140,40),'CHARGER','25x20')
rect(5,12,35,62,(255,245,160),(190,170,40),'BATTERY','30x50')
for i,x in enumerate((38,74,110)): rect(x,39,x+34,64,(255,190,190),(200,60,60),f'IRF #{i+1}','34x25')
rect(43,8,88,26,(170,210,255),(40,100,200),'NANO','45x18, pins up')
rect(92,2,111,32,(255,200,150),(220,110,30),'WAGO','x3 stacked')
rect(112,9.4,150,28.6,None,(80,80,80),'','',1); d.text(P(118,31),'switch above',fill=(80,80,80),font=fs,anchor='mm')
for y in (22,42,62):
    cx,cy=P(20,y); r=8.75*S; d.ellipse([cx-r,cy-r,cx+r,cy+r],outline=(0,140,0),width=3)
d.text(P(20,76),'buttons (lid)',fill=(0,120,0),font=fs,anchor='mm')
for (x,y) in ((3.8,3.8),(146.2,3.8),(3.8,80.2),(146.2,80.2)):
    cx,cy=P(x,y); r=4.2*S; d.ellipse([cx-r,cy-r,cx+r,cy+r],fill=(120,120,120))
a=P(Lin+T,19); d.rectangle([a[0]-6,a[1]-16,a[0]+6,a[1]+16],fill=(30,30,30)); d.text((a[0]+12,a[1]),'Type-C\n+ switch',fill='black',font=fs,anchor='lm')
a=P(Lin+T,35.5); d.ellipse([a[0]-8,a[1]-8,a[0]+8,a[1]+8],fill=(30,30,30)); d.text((a[0]+12,a[1]+6),'cable',fill='black',font=fs,anchor='lt')
d.text((pad,H-40),f'inside {Lin} x {Win} x 32 mm  |  outside {Lin+2*T} x {Win+2*T} x 36.5 mm  |  top view, to scale',fill='black',font=fs)
im.save('layout3.png')
