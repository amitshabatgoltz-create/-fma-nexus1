from PIL import Image, ImageDraw, ImageFont
S=6  # px per mm
Lin,Win,T=136,84,2
pad=90
W=int((Lin+2*T)*S+2*pad); H=int((Win+2*T)*S+2*pad+60)
im=Image.new('RGB',(W,H),'white'); d=ImageDraw.Draw(im)
try: f=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',15); fs=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',12)
except: f=fs=ImageFont.load_default()
def P(x,y): return (pad+(T+x)*S, pad+(T+Win-y)*S)
def rect(x0,y0,x1,y1,fill,outline,label='',sub='',dash=False):
    a=P(x0,y1); b=P(x1,y0)
    d.rectangle([a,b],fill=fill,outline=outline,width=3 if not dash else 1)
    cx=(a[0]+b[0])/2; cy=(a[1]+b[1])/2
    if label: d.text((cx,cy-(8 if sub else 0)),label,fill='black',font=f,anchor='mm')
    if sub: d.text((cx,cy+11),sub,fill=(70,70,70),font=fs,anchor='mm')
# outer wall
d.rounded_rectangle([P(-T,Win+T),P(Lin+T,-T)],radius=5*S,outline='black',width=4,fill=(245,245,245))
# jumper clearance zones (light)
for x in (27,62,97): rect(x,8,x+34,20,(255,240,220),(230,180,120),'','jumpers',dash=True)
rect(56,52,106,84,(235,245,255),(150,180,220),'','',dash=True)
# parts
rect(0,8,25,28,(255,220,150),(200,140,40),'CHARGER','25x20')
rect(8,54,58,84,(255,245,160),(190,170,40),'BATTERY','50x30')
for i,x in enumerate((27,62,97)): rect(x,20,x+34,45,(255,190,190),(200,60,60),f'IRF #{i+1}','34x25')
rect(60,60,105,78,(170,210,255),(40,100,200),'NANO','45x18 (pins up)')
rect(110,54,129,84,(255,200,150),(220,110,30),'WAGO x3','stacked 19x30')
rect(27,45,136,52,(235,235,235),(170,170,170),'','wire channel',dash=True)
# corner posts
for (x,y) in ((4,4),(Lin-4,4),(4,Win-4),(Lin-4,Win-4)):
    cx,cy=P(x,y); r=3.5*S; d.ellipse([cx-r,cy-r,cx+r,cy+r],fill=(120,120,120))
# wall features
a=P(-T,18); d.rectangle([a[0]-6,a[1]-14,a[0]+6,a[1]+14],fill=(30,30,30)); d.text((a[0]-10,a[1]),'Type-C\n+ switch',fill='black',font=fs,anchor='rm')
a=P(Lin+T,48.5); d.ellipse([a[0]-8,a[1]-8,a[0]+8,a[1]+8],fill=(30,30,30)); d.text((a[0]+12,a[1]),'cable',fill='black',font=fs,anchor='lm')
# buttons (on lid) as circles
for x in (18,33,48):
    cx,cy=P(x,69); r=6.2*S; d.ellipse([cx-r,cy-r,cx+r,cy+r],outline=(0,140,0),width=3)
d.text(P(33,62),'buttons (in the lid, above)',fill=(0,120,0),font=fs,anchor='mm')
# switch footprint above charger
rect(0,8.4,38,27.6,None,(80,80,80),'','',dash=True); d.text(P(31,30),'switch above',fill=(80,80,80),font=fs,anchor='mm')
d.text((pad,H-45),f'inside {Lin} x {Win} x 32 mm   |   outside about {Lin+2*T} x {Win+2*T} x 37 mm   |   top view, 1 square = to scale',fill='black',font=fs)
im.save('layout.png')
