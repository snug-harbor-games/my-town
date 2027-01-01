# Mac's wardrobe with the same kind of light as the other toolbar icons: brighter wood, a light edge, soft slanted shine, deeper shaded side
# For the My Closet toolbar button (Jan 1, 2027): images/closet-room.jpg -> images/wardrobe-icon.png; it is inside tools/toolbar.html 160 px tall. Mac: not too much shine
from PIL import Image,ImageDraw,ImageFilter,ImageChops,ImageEnhance
import os
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
k=3.4375;r=Image.open('images/closet-room.jpg').convert('RGB')
def mask(f):
    m=Image.new('L',r.size);d=ImageDraw.Draw(m);f(d);return m
def R(d,a,rad,v=255): d.rounded_rectangle([q*k for q in a],rad,fill=v)
def P(d,pts,v=255): d.polygon([(x*k,y*k) for x,y in pts],fill=v)
def body(d):
    R(d,(230.5,77,410,87.5),14);R(d,(236,84,404.5,296),8);P(d,((240,294),(262,294),(256,306),(244,306)));P(d,((380,294),(402,294),(397,306),(384,306)))
M=mask(body)
c=ImageEnhance.Color(ImageEnhance.Brightness(r).enhance(1.05)).enhance(1.05)
def tint(c,col,m,a):
    return Image.composite(Image.blend(c,Image.new('RGB',c.size,col),a),c,m)
doors=mask(lambda d:(R(d,(243,95,319,289),10),R(d,(321,95,398,289),10)))
panels=mask(lambda d:[R(d,b,6) for b in ((252,104,309,209),(331,104,388,209),(252,221,309,279),(331,221,388,279))])
# shaded right side of each door, panels a little deeper so they read when small
c=tint(c,(176,92,32),panels,.16)
side=mask(lambda d:(P(d,((300,95),(320,95),(320,290),(284,290))),P(d,((380,95),(405,95),(405,296),(364,296)))))
c=tint(c,(160,78,24),ImageChops.darker(side,M),.14)
# soft wood light: the left part of each door is lighter with a curved edge, and each panel has a light lower lip
def curve(d):
    for x0,w in ((243,40),(321,40)):
        d.ellipse([(x0-70)*k,40*k,(x0+w)*k,330*k],fill=255)
c=tint(c,(255,196,112),ImageChops.darker(mask(curve),mask(lambda d:(R(d,(243,95,319,289),10),R(d,(321,95,398,289),10)))),.16)
for p in ((252,104,309,209),(331,104,388,209),(252,221,309,279),(331,221,388,279)):
    x,y,X,Y=p
    c=tint(c,(255,214,140),mask(lambda d:(R(d,(x,Y-1,X,Y+1.8),4),R(d,(X-1,y,X+1.8,Y),4))),.3)
    c=tint(c,(130,60,18),mask(lambda d:(R(d,(x-.5,y-.5,X,y+2.2),4),R(d,(x-.5,y-.5,x+2.2,Y),4))),.55)
# light top rail and light left edges; panel edges
c=tint(c,(255,222,150),mask(lambda d:R(d,(234,78.5,406,81.5),5)),.4)
c=tint(c,(255,214,140),mask(lambda d:(R(d,(237,90,240.5,292),5),R(d,(322.5,97,325.5,287),5))),.3)
c=tint(c,(140,66,20),mask(lambda d:R(d,(236,87.5,404.5,91),0)),.45)
c=tint(c,(130,60,18),mask(lambda d:R(d,(319,93,322,291),0)),.6)
# the handles, a little bigger and gold so they show at button size
d=ImageDraw.Draw(c)
for x in (313,327):
    R(d,(x-3.4,181,x+3.4,203),12,(150,84,24));R(d,(x-3,181,x+2.6,201),11,(255,205,84));R(d,(x-2,183,x-.4,193),4,(255,243,196))
c=c.convert('RGBA');c.putalpha(M);c=c.crop(M.getbbox());c.thumbnail((420,420),Image.LANCZOS);c.save('images/wardrobe-icon.png')
