import os
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
from reportlab.lib.units import inch as I
LA=[("BACK (main)",0,0,6.75,5.5,0),("ECO SIDE",6.75,0,1.75,6.1875,1)]
LB=[("BACK (strip)",0,0,6.75,1.375,0),("TOP",0,1.375,7.0625,2.0625,0),
    ("QR SIDE",0,3.4375,7.0625,2.0625,0),("FRONT",7.0625,3.4375,1.4375,2.0625,1),
    ("SEAL",7.0625,0.6875,1.4375,2.75,1)]   # strip first: right under BACK (main)
c=canvas.Canvas(os.path.join(os.path.dirname(os.path.abspath(__file__)),"output","filament-box-1-sheet-per-box-avery18126.pdf"),pagesize=letter)
c.setTitle("Filament box stickers - 1 sheet per box (Avery 18126)")
for lab,ty in ((LA,0),(LB,5.5)):
    for n,x,y,w,h,rot in lab:
        X=x*I;Y=(11-ty-y-h)*I
        c.setStrokeGray(0);c.setLineWidth(0.5)
        for (x1,y1,x2,y2) in ((X,Y,X+w*I,Y),(X,Y+h*I,X+w*I,Y+h*I),(X,Y,X,Y+h*I),(X+w*I,Y,X+w*I,Y+h*I)):
            if y1==y2 and any(abs(y1-l*I)<0.01*I for l in (0,5.5,11)):continue   # sheet border / label join: already split
            if x1==x2 and any(abs(x1-l*I)<0.01*I for l in (0,8.5)):continue
            c.line(x1,y1,x2,y2)
        c.saveState();c.translate(X+w*I/2,Y+h*I/2)
        if rot:c.rotate(90)
        c.setFillGray(0.55);c.setFont("Helvetica-Bold",9 if min(w,h)>0.8 else 7)
        dims=f'{w:.4g}" x {h:.4g}"' if not rot else f'{h:.4g}" x {w:.4g}"'
        if min(w,h)>0.8:
            c.drawCentredString(0,2,n);c.setFont("Helvetica",7);c.drawCentredString(0,-8,dims)
        else:
            c.drawCentredString(0,-3,n+"  "+dims)
        c.restoreState()
c.setDash(2,3);c.setStrokeGray(0.7);c.setLineWidth(0.3);c.line(0,5.5*I,8.5*I,5.5*I)
c.save()
