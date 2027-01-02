from PIL import Image, ImageDraw, ImageFilter, ImageChops
import os
src='map-art/trees-source.png'   # Mac's Gemini picture (Jan 1, 2027); run from the My Game folder
im=Image.open(src).convert('RGB'); W,H=im.size; print(W,H)
names=['tree-round','tree-tall','tree-clumps','bush-small','bush-wide','bush-flowers']
os.makedirs('map-art',exist_ok=True); os.makedirs('items/map',exist_ok=True)
sheet=Image.new('RGB',(1500,760),(166,196,122))
for n,name in enumerate(names):
    c=im.crop((n%3*W//3,0 if n<3 else int(H*.58),(n%3+1)*W//3,int(H*.58) if n<3 else H))
    # every color here is strong, so how far the smallest channel is from white says how solid a pixel is
    mn=ImageChops.darker(ImageChops.darker(*c.split()[:2]),c.split()[2])
    solid=mn.point(lambda v:255 if v<165 else 0)
    a=mn.point(lambda v:0 if v>=240 else 255 if v<=150 else int((240-v)/90*255))
    a=ImageChops.multiply(a,solid.filter(ImageFilter.MaxFilter(5)))
    # edge colors come from just inside, so no white rim
    inner=mn.point(lambda v:255 if v<140 else 0).filter(ImageFilter.MinFilter(5))
    base=Image.composite(c,Image.new('RGB',c.size),inner).convert('RGBA'); base.putalpha(inner)
    fill=Image.new('RGBA',c.size)
    for r in (9,5,3,1.5):
        p=base.convert('RGBa').filter(ImageFilter.GaussianBlur(r)).convert('RGBA')
        m=p.getchannel('A').point(lambda v:255 if v>6 else 0); p.putalpha(255); fill.paste(p,(0,0),m)
    edge=a.point(lambda v:255 if v>=255 else 0).filter(ImageFilter.MinFilter(3))
    o=Image.composite(c,fill.convert('RGB'),edge).convert('RGBA'); o.putalpha(a)
    bb=a.getbbox(); o=o.crop(bb); o.save(f'map-art/{name}.png')
    s=o.resize((round(o.width*.42),round(o.height*.42)),Image.LANCZOS); s.save(f'items/map/{name}.webp',quality=92,method=6)
    print(name,o.size,s.size,os.path.getsize(f'items/map/{name}.webp'))
    k=340/max(o.size); t=o.resize((round(o.width*k),round(o.height*k)),Image.LANCZOS); sheet.paste(t,(n%3*500+60,n//3*380+20),t)
