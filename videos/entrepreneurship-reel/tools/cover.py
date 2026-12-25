"""Cover: python tools/render3d.py 100 48 out/cover 890, then python tools/cover.py -> renders/cover.jpg"""
import sys,os;R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));src=sys.argv[1] if len(sys.argv)>1 else R+'/out/cover';sys.argv=['comp.py',src,'none','none'];sys.path[:0]=[R+'/src',R+'/tools']
import comp,cv2;from words import *
T=T0+890/FPS;f=dict(ref=T,wall=w(.35),lit='full');comp.L[:]=stack(214,24,Z(e('IDEA',0,c=ORG,k=X)+u('سے',0),0,126,maxw=860,**f),Z(e('BUSINESS',0,k=X)+u('تک',0),0,126,maxw=880,**f),bottom=560)
os.makedirs(R+'/renders',exist_ok=True);I=comp.frame(890);I=np.vstack([I[100:10:-1],I[:-90]]);cv2.imwrite(R+'/renders/cover.jpg',I,[cv2.IMWRITE_JPEG_QUALITY,94])
