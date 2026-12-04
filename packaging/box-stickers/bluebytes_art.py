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
# one sheet per filament colour: python bluebytes_art.py --color velvet-pink
COLORS={"arctic-white":("Arctic White","#FFFFFF"),"velvet-pink":("Velvet Pink","#C9748F")}
import argparse
_ap=argparse.ArgumentParser();_ap.add_argument("--color",choices=COLORS,default="arctic-white");COLOR_KEY=_ap.parse_args().color
OUT=os.path.join(HERE,"output",f"bluebytes-bedrock-v1-stickers-{COLOR_KEY}.pdf")
c=canvas.Canvas(OUT,pagesize=letter);c.setTitle(f"BlueBytes Bedrock V1 box stickers - {COLORS[COLOR_KEY][0]}")

def logo(cx,cy,size,align="c",c1=None,c2=None):
    """BlueBytes: "Blue" in navy, "Bytes" in blue (c1/c2 override, e.g. on a navy background). align c / l / r at cx"""
    c.setFont("Helvetica-Bold",size)
    w1=c.stringWidth("Blue","Helvetica-Bold",size);w2=c.stringWidth("Bytes","Helvetica-Bold",size)
    x={"c":cx-(w1+w2)/2,"l":cx,"r":cx-w1-w2}[align]
    c.setFillColor(c1 or NAVY);c.drawString(x,cy,"Blue");c.setFillColor(c2 or BLUE);c.drawString(x+w1,cy,"Bytes")
    return w1+w2

# what's in the box comes first on every sticker; the company name always sits small at the bottom right of the content
PRODUCT="Bedrock v1.0";KIND="Card Risers"
COLOR_NAME=COLORS[COLOR_KEY][0];COLOR_FILL=HexColor(COLORS[COLOR_KEY][1])

def colour(x,y,size):
    """filament-box style colour: a swatch circle (black outline, filled with the colour) centred over the name;
    x = left edge, y = the name's baseline. Returns the top of the circle."""
    r=size*1.24;tw=c.stringWidth(COLOR_NAME,"Helvetica",size)
    c.setFillColor(BLUE);c.setFont("Helvetica",size);c.drawString(x,y,COLOR_NAME)
    cy=y+size*0.75+size*0.35+r
    c.setStrokeColor(HexColor("#000000"));c.setLineWidth(1.0);c.setFillColor(COLOR_FILL);c.circle(x+tw/2,cy,r,fill=1,stroke=1)
    return cy+r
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

def cut_edges(X,Y,W,H):
    """cut line round a piece, leaving out edges on the sheet border or on the join between the two labels (already split)"""
    on=lambda v,lines:any(abs(v-l*I)<0.01*I for l in lines)
    for (x1,y1,x2,y2) in ((X,Y,X+W,Y),(X,Y+H,X+W,Y+H),(X,Y,X,Y+H),(X+W,Y,X+W,Y+H)):
        if y1==y2 and on(y1,(0,5.5,11)):continue
        if x1==x2 and on(x1,(0,8.5)):continue
        c.line(x1,y1,x2,y2)

def piece(x,y,w,h,ty,rot,draw):
    X=x*I;Y=(11-ty-y-h)*I
    c.saveState()
    c.setStrokeColor(HexColor("#333333"));c.setLineWidth(0.6);c.setDash(2,2);cut_edges(X,Y,w*I,h*I);c.setDash()   # cut line
    p=c.beginPath();p.rect(X,Y,w*I,h*I);c.clipPath(p,stroke=0,fill=0)
    if rot:
        c.translate(X+w*I,Y);c.rotate(90);draw(h*I,w*I)
    else:
        c.translate(X,Y);draw(w*I,h*I)
    c.restoreState()

def side(w,h):
    c.setStrokeColor(BLUE);c.setLineWidth(1.2);c.line(0.35*I,0.1*I,w-0.35*I,0.1*I)   # thin rule instead of a filled bar (less ink)
    b=title(0.35*I,h-(0.3 if h>=2*I else 0.15)*I,14,26)   # less top margin on short stickers so the swatch clears the title
    c.setFillColor(NAVY);c.setFont("Helvetica-Bold",26);c.drawRightString(w-0.35*I,h-0.75*I,"30")
    c.setFont("Helvetica",8);c.setFillColor(BLUE);c.drawRightString(w-0.35*I,h-0.95*I,"PIECES")
    colour(0.35*I,0.3*I,10)                       # colour bottom left, company bottom right, same baseline
    logo(w-0.35*I,0.3*I,12,"r")

ORDER_URL="https://docs.google.com/forms/d/e/1FAIpQLSf-LdRSAhGQKbbWcrMXH6cxN97_X4RDz4HOTWUC1h8BUIBxMw/viewform"

def qr_code(x,y,size,url):
    """vector QR code, size x size points, lower left at x, y (includes the quiet zone)"""
    from reportlab.graphics.barcode import qr
    from reportlab.graphics.shapes import Drawing
    from reportlab.graphics import renderPDF
    wdg=qr.QrCodeWidget(url,barLevel="M");x0,y0,x1,y1=wdg.getBounds()
    d=Drawing(size,size,transform=[size/(x1-x0),0,0,size/(y1-y0),0,0]);d.add(wdg)
    renderPDF.draw(d,c,x,y)

def qr_side(w,h):
    """side sticker plus the order-more QR code between the title and the count"""
    side(w,h)
    q=h-0.5*I;qx=w-0.35*I-0.9*I-0.25*I-q;qy=(h-q)/2+0.03*I
    qr_code(qx,qy,q,ORDER_URL)
    c.setFillColor(NAVY);c.setFont("Helvetica-Bold",13);c.drawRightString(qx-0.08*I,qy+q/2+2,"Order more")
    c.setFillColor(BLUE);c.setFont("Helvetica",9);c.drawRightString(qx-0.08*I,qy+q/2-11,"Scan the code")

def front(w,h):
    title(0.18*I,h-0.15*I,10,20)
    colour(0.18*I,0.18*I,8)
    logo(w-0.15*I,0.18*I,9,"r")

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

def colour_inset(bx,by,bw,bh):
    """inset with a big swatch circle (black outline, filled with the colour) and the colour name as its caption"""
    c.setStrokeColor(MID);c.setLineWidth(0.6);c.setFillColor(HexColor("#FFFFFF"));c.roundRect(bx,by,bw,bh,6,fill=1,stroke=1)
    cap=0.3*I;r=0.34*I
    c.setStrokeColor(HexColor("#000000"));c.setLineWidth(1.2);c.setFillColor(COLOR_FILL)
    c.circle(bx+bw/2,by+cap+(bh-cap)/2,r,fill=1,stroke=1)
    c.setFillColor(NAVY);c.setFont("Helvetica-Bold",9);c.drawCentredString(bx+bw/2,by+0.11*I,COLOR_NAME)

def back_main(w,h):
    m=0.35*I                                              # side margin (the Zion strip with the logo goes right under this sticker)
    bw,bh,gap=(w-2*m-2*0.12*I)/3,1.4*I,0.12*I;by=0.35*I   # three insets across the full width
    # single riser: drawn first (the title goes over its empty top-left corner), bottom just above the insets
    im,a=img("bedrock_riser_bw.png");rw=5.6*I;rh=rw*a
    c.drawImage(im,(w-rw)/2,by+bh+0.08*I,rw,rh,mask="auto")
    b=title(0.4*I,h-0.35*I,18,32)
    c.setFillColor(NAVY);c.setFont("Helvetica-Bold",32);c.drawRightString(w-m,b,"30")     # count, top right, on the title's baseline
    c.setFont("Helvetica",8);c.setFillColor(BLUE);c.drawRightString(w-m,b-0.2*I,"PIECES")
    inset(m,by,bw,bh,"bedrock_stack_30_bw.png","Packed stack of 30")
    inset(m+bw+gap,by,bw,bh,"bedrock_linked_3_bw.png","Links together")
    colour_inset(m+2*(bw+gap),by,bw,bh)
    c.setFillColor(BLUE);c.setFont("Helvetica",8)

STRIP_H=0.625                                    # the "Fits a standard Zion case" band at the bottom of the strip piece
def back_strip(w,h):
    """the piece under the back main: plain back-plate extension on top (uses the spare sheet space, covers more of the box), band at the bottom"""
    m=0.06*I;sh=STRIP_H*I                        # blue outline instead of a filled band (less ink)
    c.setStrokeColor(BLUE);c.setLineWidth(1.5);c.roundRect(m,m,w-2*m,sh-2*m,5,fill=0,stroke=1)
    c.setFillColor(NAVY);c.setFont("Helvetica-Bold",11)
    c.drawCentredString(w/2,sh/2-4,"Fits a standard Zion case")
    logo(w-0.3*I,sh/2-3.5,10,"r")

def seal(w,h):
    """lid seal, 2.75 in along the box edge, wraps from the back plate over to the top; logo centred on the fold"""
    m=0.06*I
    c.setStrokeColor(BLUE);c.setLineWidth(1.2);c.roundRect(m,m,w-2*m,h-2*m,5,fill=0,stroke=1)
    logo(w/2,h/2-3.5,10)

# top label
piece(0,0,6.75,5.5,0,0,back_main)
piece(6.75,0,1.75,6.1875,0,1,side)                   # eco side: from the top of the sheet down to the top of the seal (crosses the label join)
# bottom label: the back strip first, so it sits right under the back main across the label join
piece(0,0,6.75,1.375,5.5,0,back_strip)            # 0.75 in back-plate extension + 0.625 in band
piece(0,1.375,7.0625,2.0625,5.5,0,side)          # top
piece(0,3.4375,7.0625,2.0625,5.5,0,qr_side)      # QR side, same size as the top: the three fill the bottom label exactly
piece(7.0625,3.4375,1.4375,2.0625,5.5,1,front)  # fills the corner: right and bottom are the sheet edge, no extra cuts
piece(7.0625,0.6875,1.4375,2.75,5.5,1,seal)      # lid seal, sitting right on the front tab: they share one cut
c.save()
