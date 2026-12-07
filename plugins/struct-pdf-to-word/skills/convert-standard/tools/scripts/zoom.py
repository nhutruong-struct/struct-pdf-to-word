import sys, fitz
# zoom.py orig new out page x0 y0 x1 y1 [dpi]
a=fitz.open(sys.argv[1]); b=fitz.open(sys.argv[2]); out=sys.argv[3]; n=int(sys.argv[4])
r=fitz.Rect(*map(float, sys.argv[5:9])); dpi=int(sys.argv[9]) if len(sys.argv)>9 else 90
pa=fitz.Pixmap(fitz.csRGB,a[n-1].get_pixmap(dpi=dpi,clip=r)); pb=fitz.Pixmap(fitz.csRGB,b[n-1].get_pixmap(dpi=dpi,clip=r))
o=fitz.Pixmap(fitz.csRGB,fitz.IRect(0,0,max(pa.width,pb.width),pa.height+pb.height+6),False); o.clear_with(90)
pa.set_origin(0,0); o.copy(pa,pa.irect); pb.set_origin(0,pa.height+6); o.copy(pb,pb.irect); o.save(out)
