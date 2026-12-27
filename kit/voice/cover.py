"""Cover image: python3 cover.py still.png "NEVER YAWN" cover.jpg [accent word]   Still = a strong frame rendered WITHOUT captions, 9:16 or 16:9."""
import sys,os
from PIL import Image,ImageDraw,ImageFont
src,txt,out=sys.argv[1:4];hot=(sys.argv[4] if len(sys.argv)>4 else txt.split()[-1]).upper()
H=os.path.dirname(os.path.abspath(__file__));F=H+'/../work/fonts/Lilita.ttf'
im=Image.open(src).convert('RGB');v=im.height>im.width;W,h=(1080,1920) if v else (1280,720)
k=max(W/im.width,h/im.height);im=im.resize((round(im.width*k),round(im.height*k)),Image.LANCZOS)
x,y=(im.width-W)//2,(im.height-h)//2;im=im.crop((x,y,x+W,y+h));d=ImageDraw.Draw(im)
w=txt.upper().split();assert len(w)<=5,'Five words at most'
n=1 if len(w)<3 and not v else 2;c=(len(w)+n-1)//n;L=[w[i:i+c] for i in range(0,len(w),c)]
s=300 if v else 190
while max(d.textlength(' '.join(l),ImageFont.truetype(F,s)) for l in L)>W*.86:s-=4
f=ImageFont.truetype(F,s);Y=h*(.09 if v else .05)
for l in L:
    X=(W-d.textlength(' '.join(l),f))/2
    for q in l:
        d.text((X,Y),q,font=f,fill='#FFD21F' if q.strip('.,!?')==hot else 'white',stroke_width=max(8,s//11),stroke_fill='black');X+=d.textlength(q+' ',f)
    Y+=s*1.02
im.save(out,quality=90);print(out,os.path.getsize(out)//1024,'KB')
