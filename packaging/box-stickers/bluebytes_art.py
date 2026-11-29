import math
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
from reportlab.lib.units import inch as I
from reportlab.lib.colors import HexColor
NAVY=HexColor("#0B2545");BLUE=HexColor("#1E6FD9");ICE=HexColor("#E6F0FB");MID=HexColor("#9DB8D9");GREY=HexColor("#C8CED6")
import os
HERE=os.path.dirname(os.path.abspath(__file__))
IMG=os.path.join(HERE,"..","..","images")
from PIL import Image, ImageDraw
from reportlab.lib.utils import ImageReader
def clean(name):
    im=Image.open(os.path.join(IMG,name)).convert("L")
    for xy in ((0,0),(im.width-1,0),(0,im.height-1),(im.width-1,im.height-1)):
        ImageDraw.floodfill(im,xy,255,thresh=12)
    return ImageReader(im)
OUT=os.path.join(HERE,"output","bluebytes-bedrock-v1-stickers.pdf")
c=canvas.Canvas(OUT,pagesize=letter);c.setTitle("BlueBytes Bedrock V1 box stickers")

def logo(cx,cy,size,align="c"):
    c.setFont("Helvetica-Bold",size)
    w1=c.stringWidth("Blue","Helvetica-Bold",size);w2=c.stringWidth("Bytes","Helvetica-Bold",size)
    x=cx-(w1+w2)/2 if align=="c" else cx
    c.setFillColor(NAVY);c.drawString(x,cy,"Blue");c.setFillColor(BLUE);c.drawString(x+w1,cy,"Bytes")
    return w1+w2

def poly(pts,fill):
    p=c.beginPath();p.moveTo(*pts[0])
    for q in pts[1:]:p.lineTo(*q)
    p.close();c.setFillColor(fill);c.setStrokeColor(NAVY);c.setLineWidth(0.6);c.drawPath(p,fill=1,stroke=1)

def iso_block(ox,oy,s,L,W,H,top=ICE,left=MID,right=HexColor("#6F93C2")):
    k=math.cos(math.radians(30));m=0.5
    P=lambda x,y,z:(ox+(x-y)*k*s,oy+(x+y)*m*s+z*s)
    poly([P(0,0,0),P(0,W,0),P(0,W,H),P(0,0,H)],right)
    poly([P(0,0,0),P(L,0,0),P(L,0,H),P(0,0,H)],left)
    poly([P(0,0,H),P(L,0,H),P(L,W,H),P(0,W,H)],top)
    return P

def piece(x,y,w,h,ty,rot,draw):
    X=x*I;Y=(11-ty-y-h)*I
    c.saveState()
    c.setStrokeColor(GREY);c.setLineWidth(0.4);c.setDash(1,2);c.rect(X,Y,w*I,h*I);c.setDash()
    p=c.beginPath();p.rect(X,Y,w*I,h*I);c.clipPath(p,stroke=0,fill=0)
    if rot:
        c.translate(X+w*I,Y);c.rotate(90);draw(h*I,w*I)
    else:
        c.translate(X,Y);draw(w*I,h*I)
    c.restoreState()

def side(w,h):
    c.setFillColor(NAVY);c.rect(0,0,w,0.12*I,fill=1,stroke=0)
    lw=logo(0.35*I,h-0.75*I,22,"l")
    c.setFillColor(NAVY);c.setFont("Helvetica-Bold",15);c.drawString(0.35*I,h-1.1*I,"Bedrock V1")
    c.setFillColor(BLUE);c.setFont("Helvetica",10);c.drawString(0.35*I,h-1.38*I,"Riser  ·  Arctic White")
    c.setFillColor(NAVY);c.setFont("Helvetica-Bold",26);c.drawRightString(w-0.35*I,h-1.05*I,"30x")
    c.setFont("Helvetica",8);c.setFillColor(BLUE);c.drawRightString(w-0.35*I,h-1.3*I,"PIECES")

def front(w,h):
    logo(w/2,h/2-5,15)

def back_main(w,h):
    logo(0.4*I,h-0.7*I,22,"l")
    c.setFillColor(NAVY);c.setFont("Helvetica-Bold",13);c.drawRightString(w-0.4*I,h-0.68*I,"Bedrock V1")
    rw=5.9*I;rh=rw*1536/3096
    c.drawImage(clean("bedrock_riser_bw.png"),(w-rw)/2,h-0.95*I-rh,rw,rh,mask="auto")
    bw,bh=2.3*I,1.5*I;bx,by=w-bw-0.35*I,0.35*I
    c.setStrokeColor(MID);c.setLineWidth(0.6);c.setFillColor(HexColor("#F6F9FD"));c.roundRect(bx,by,bw,bh,6,fill=1,stroke=1)
    iw=1.6*I;ih=iw*1890/2907
    c.drawImage(clean("bedrock_stack_30_bw.png"),bx+(bw-iw)/2,by+0.3*I,iw,ih,mask="auto")
    c.setFillColor(NAVY);c.setFont("Helvetica-Bold",10);c.drawCentredString(bx+bw/2,by+0.1*I,"Packed stack of 30")
    c.setFillColor(NAVY);c.setFont("Helvetica-Bold",14);c.drawString(0.4*I,1.05*I,"Card riser")
    c.setFillColor(BLUE);c.setFont("Helvetica",10);c.drawString(0.4*I,0.8*I,"Arctic White  \u00b7  30 pieces")
    c.drawString(0.4*I,0.58*I,"Fits a standard Zion case")

def back_strip(w,h):
    c.setFillColor(NAVY);c.rect(0,0,w,h,fill=1,stroke=0)
    c.setFillColor(HexColor("#FFFFFF"));c.setFont("Helvetica-Bold",11)
    c.drawCentredString(w/2,h/2-4,"Fits a standard Zion case")

# top label
piece(0,0,6.5,5.5,0,0,back_main)
piece(6.5,0,2,5.0625,0,1,side)
# bottom label
piece(0,0,7.0625,2.3125,5.5,0,side)
piece(0,2.3125,6.5625,2.0625,5.5,0,side)
piece(6.5625,2.3125,1.0625,2.0625,5.5,1,front)
piece(0,4.375,6.5625,0.625,5.5,0,back_strip)
c.save()
