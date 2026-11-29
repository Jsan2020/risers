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

def logo(cx,cy,size,align="c",c1=None,c2=None):
    """BlueBytes: "Blue" in blue, "Bytes" in navy (c1/c2 override, e.g. on a navy background). align c / l / r at cx"""
    c.setFont("Helvetica-Bold",size)
    w1=c.stringWidth("Blue","Helvetica-Bold",size);w2=c.stringWidth("Bytes","Helvetica-Bold",size)
    x={"c":cx-(w1+w2)/2,"l":cx,"r":cx-w1-w2}[align]
    c.setFillColor(c1 or BLUE);c.drawString(x,cy,"Blue");c.setFillColor(c2 or NAVY);c.drawString(x+w1,cy,"Bytes")
    return w1+w2

# what's in the box comes first on every sticker; the company name always sits small at the bottom right of the content
PRODUCT="Bedrock v1.0";KIND="Card Risers"
COLOR_NAME="Arctic White";COLOR_FILL=HexColor("#FFFFFF")

def colour(x,y,size,extra=""):
    """filament-box style colour: the name, then a swatch circle (black outline, filled with the colour), then extra; y = text baseline"""
    r=size*1.24;cy=y+size*0.36;g=size*0.4
    c.setFillColor(BLUE);c.setFont("Helvetica",size);c.drawString(x,y,COLOR_NAME)
    cx=x+c.stringWidth(COLOR_NAME,"Helvetica",size)+g+r
    c.setStrokeColor(HexColor("#000000"));c.setLineWidth(1.0);c.setFillColor(COLOR_FILL);c.circle(cx,cy,r,fill=1,stroke=1)
    if extra:c.setFillColor(BLUE);c.drawString(cx+r+g,y,extra.lstrip())
def title(x,top,s1,s2):
    """product line ("Bedrock v1.0", blue) over the kind ("Card Risers", navy, big); top = top of the block"""
    c.setFillColor(BLUE);c.setFont("Helvetica-Bold",s1);c.drawString(x,top-s1,PRODUCT)
    c.setFillColor(NAVY);c.setFont("Helvetica-Bold",s2);c.drawString(x,top-s1-0.2*s1-s2*0.95,KIND)
    return top-s1-0.2*s1-s2*0.95          # baseline of the big line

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
    c.setStrokeColor(BLUE);c.setLineWidth(1.2);c.line(0.35*I,0.1*I,w-0.35*I,0.1*I)   # thin rule instead of a filled bar (less ink)
    b=title(0.35*I,h-0.3*I,14,26)
    c.setFillColor(NAVY);c.setFont("Helvetica-Bold",26);c.drawRightString(w-0.35*I,h-0.75*I,"30x")
    c.setFont("Helvetica",8);c.setFillColor(BLUE);c.drawRightString(w-0.35*I,h-0.95*I,"PIECES")
    colour(0.35*I,0.3*I,10)                       # colour bottom left, company bottom right, same baseline
    logo(w-0.35*I,0.3*I,12,"r")

def front(w,h):
    title(0.15*I,h-0.12*I,8,15)
    colour(0.15*I,0.16*I,7)
    logo(w-0.12*I,0.16*I,7,"r")

def img(name):
    """cleaned image and its aspect (h / w), read from the file so re-renders with a new size still fit"""
    im=clean(name);iw,ih=im.getSize();return im,ih/iw

def inset(bx,by,bw,bh,name,caption):
    c.setStrokeColor(MID);c.setLineWidth(0.6);c.setFillColor(HexColor("#FFFFFF"));c.roundRect(bx,by,bw,bh,6,fill=1,stroke=1)   # white, so the images' own white background blends in
    im,a=img(name);pad=0.12*I;cap=0.3*I
    iw=bw-2*pad;ih=iw*a
    if ih>bh-cap-pad:ih=bh-cap-pad;iw=ih/a
    c.drawImage(im,bx+(bw-iw)/2,by+cap+(bh-cap-pad-ih)/2,iw,ih,mask="auto")
    c.setFillColor(NAVY);c.setFont("Helvetica-Bold",9);c.drawCentredString(bx+bw/2,by+0.11*I,caption)

def back_main(w,h):
    b=title(0.4*I,h-0.35*I,18,32)
    im,a=img("bedrock_riser_bw.png");rw=5.4*I;rh=rw*a
    c.drawImage(im,(w-rw)/2,b-0.15*I-rh,rw,rh,mask="auto")
    bw,bh,gap=1.85*I,1.3*I,0.12*I;by=0.62*I;bx2=w-0.35*I-bw;bx1=bx2-gap-bw
    inset(bx1,by,bw,bh,"bedrock_stack_30_bw.png","Packed stack of 30")
    inset(bx2,by,bw,bh,"bedrock_linked_3_bw.png","Links together")
    c.setFillColor(BLUE);c.setFont("Helvetica",9)
    c.drawString(0.4*I,0.82*I,"30 pieces");c.drawString(0.4*I,0.64*I,"Fits a standard Zion case")
    colour(0.4*I,0.3*I,9)
    logo(w-0.35*I,0.3*I,14,"r")

def back_strip(w,h):
    m=0.06*I                                     # blue outline instead of a filled strip (less ink)
    c.setStrokeColor(BLUE);c.setLineWidth(1.5);c.roundRect(m,m,w-2*m,h-2*m,5,fill=0,stroke=1)
    c.setFillColor(NAVY);c.setFont("Helvetica-Bold",11)
    c.drawCentredString(w/2,h/2-4,"Fits a standard Zion case")
    logo(w-0.3*I,h/2-3.5,10,"r")

# top label
piece(0,0,6.5,5.5,0,0,back_main)
piece(6.5,0,2,5.0625,0,1,side)
# bottom label
piece(0,0,7.0625,2.3125,5.5,0,side)
piece(0,2.3125,6.5625,2.0625,5.5,0,side)
piece(6.5625,2.3125,1.0625,2.0625,5.5,1,front)
piece(0,4.375,6.5625,0.625,5.5,0,back_strip)
c.save()
