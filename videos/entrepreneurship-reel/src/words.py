"""Every word on screen, with the second it is spoken. U = Urdu, E/N/S/X = English weights and widths."""
from type import *
FAS=((0,-.10,0),(0,-1,0));w=lambda y:((0,y,0),(0,-1,0));U,E,N,X='U','E','N','X'
Z=Line;L=[]
def add(*a,**k):L.extend(stack(*a,**k))
def u(t,*a):return[(x,U,CREAM,q) for x,q in zip(t.split(),a)]            # Urdu words with their times
def e(t,*a,c=CREAM,k='S'):return[(x,k,c,q) for x,q in zip(t.split(),a)]
# A  the hook: on screen from the very first frame
f=dict(ref=.9,wall=FAS,out=2.36);add(262,26,Z(u('ہر',0)+e('SUCCESSFUL',0,k=N),0,190,maxw=880,**f),Z(e('BUSINESS',0,c=ORG,k=X),0,260,maxw=880,**f),bottom=690)
f=dict(ref=3.0,wall=w(.40),out=3.52,lit='full');add(236,10,Z(u('ایک',2.24),0,172,x=952,al='r',**f));add(1190,10,Z(u('سے شروع ہوتا ہے',2.70,2.80,3.00,3.20),0,170,maxw=820,**f))
f=dict(ref=4.6,wall=FAS,out=4.80);add(330,16,Z(u('لیکن اس',3.80,4.04)+e('IDEA',4.26,c=ORG,k=E)+u('کو',4.68),0,150,maxw=880,**f))
f=dict(ref=5.8,wall=FAS,out=6.62);add(250,16,Z(e('BUSINESS',4.84,k=X)+u('میں',5.22),0,150,maxw=880,**f),Z(u('کیسے بدلا جاتا ہے؟',5.34,5.54,5.74,6.02),0,142,maxw=880,**f),bottom=690)
f=dict(ref=7.8,wall=FAS,out=8.00);add(222,16,Z(u('آج کل کے',7.08,7.18,7.32),0,112,**f),Z(e('ADVANCED',7.42,k=X),0,150,maxw=800,**f),Z(u('دور میں',7.72,7.86),0,116,**f),bottom=690)
f=dict(ref=8.9,wall=FAS);add(230,14,Z(u('صرف',8.08)+e('IDEA',8.48,k=E)+u('ہونا ہی',8.78,8.98),0,116,**f),Z([('کافی',U,ORG,9.10),('نہیں',U,ORG,9.26)],0,178,**f),bottom=690)
# B  the market
f=dict(ref=10.9,wall=w(3.0),lit='full');add(236,24,Z(e('YOU NEED TO',10.00,10.02,10.16),0,92,**f),Z(e('UNDERSTAND THE',10.26,10.62,k=E),0,112,**f),Z(e('MARKET',10.82,c=ORG,k=X),0,260,maxw=880,**f),bottom=610)
# C  finances
f=dict(ref=12.3,wall=w(1.94));add(350,30,Z(e('MANAGE YOUR',11.66,11.98),0,112,**f),Z(e('FINANCES',12.08,c=ORG,k=X),0,240,maxw=880,**f))
# D  the plan, then the shop that lasts
f=dict(ref=12.95,wall=((0,0,.02),(0,0,1)),out=13.42,lit='full',thick=.03);add(320,20,Z(e('AND',12.50)+e('PLAN',12.78,k=X),0,210,maxw=820,**f))
f=dict(ref=14.5,wall=None,screen=True,lit='full');add(236,24,Z(e('HOW TO TURN THAT',13.42,13.44,13.46,13.50)+e('IDEA',13.56,c=ORG),0,92,maxw=880,**f),Z(e('INTO SOMETHING',13.94,14.16),0,92,**f),Z(e('SUSTAINABLE',14.36,c=ORG,k=E),0,180,maxw=890,**f),bottom=600)
# E  most people
f=dict(ref=16.6,wall=w(4.0),lit='full');add(236,30,Z(e('AND MOST PEOPLE',15.48,15.52,15.80),0,100,maxw=760,**f),Z(e("DON’T",16.08,c=ORG,k=X)+e('UNDERSTAND',16.48,k=E),0,150,maxw=850,**f),Z(e('HOW TO DO THAT',16.80,16.98,17.14,17.28),0,100,**f),bottom=600)
# F  the course (the VSO logo comes on above, see comp.py)
f=dict(ref=19.6,wall=FAS);add(520,20,Z(e('WHICH IS WHERE',18.00,18.04,18.14),0,96,out=18.32,lit='dim',**f));f=dict(ref=19.8,wall=FAS,lit='sign');add(520,26,Z(e('ENTREPRENEURSHIP',18.96,k=N),0,150,maxw=890,**f),Z(e('COURSE',19.60,c=ORG,k=X),0,150,maxw=640,**f),bottom=760)
# G  opportunities
f=dict(ref=22.8,wall=((4.08,0,0),(-1,0,0)));add(226,18,Z(u('جس میں آپ کو',20.98,21.04,21.14,21.24),0,110,lit='full',**f),Z(e('BUSINESS',21.36,k=E),0,128,lit='full',**f),Z(e('OPPORTUNITIES',21.64,c=ORG,k=N),0,176,maxw=880,**f),Z(e('IDENTIFY',22.18,k=E)+u('کرنا سکھایا جاتا ہے',22.66,22.92,23.16,23.42),0,108,lit='full',maxw=890,**f),bottom=880)
# H, I  research and planning
f=dict(ref=24.8,wall=w(4.14));add(262,26,Z(u('اور',24.06)+e('MARKET',24.10,k=E),0,165,lit='full',maxw=800,**f),Z(e('RESEARCH',24.46,c=ORG,k=X),0,230,maxw=880,**f),bottom=690)
f=dict(ref=25.80,wall=w(2.34));add(300,26,Z(u('اور',25.12)+e('FINANCIAL',25.30,k=E),0,150,lit='full',maxw=750,**f),Z(e('PLANNING',25.84,c=ORG,k=X),0,230,maxw=880,**f))
# J  practical skills
f=dict(ref=27.4,wall=w(1.89),out=27.84);add(226,18,Z(u('جیسی',26.44),0,112,lit='full',**f),Z(e('PRACTICAL',26.54,k=E),0,150,lit='full',**f),Z(e('SKILLS',27.00,c=ORG,k=X),0,195,maxw=720,**f),Z(e('DEVELOP',27.20,k=E)+u('کرنے میں',27.52,27.78),0,112,lit='full',**f),bottom=860)
f=dict(ref=28.5,wall=w(1.89),lit='full');add(262,18,Z(u('آپ کی',27.88,28.04)+[('مدد',U,ORG,28.16)],0,172,**f),Z(u('کی جاتی ہے',28.42,28.52,28.82),0,146,**f),bottom=870)
# K  the bulb is the word "idea" again; then the business
f=dict(ref=30.3,wall=w(.35),lit='full',out=30.98);add(236,28,Z(e('SO IF YOU',29.40,29.44,29.98),0,128,**f),Z(e('HAVE AN',30.08,30.20),0,128,**f),bottom=600)
f=dict(ref=32.0,wall=FAS,out=32.60);add(236,28,Z(e('AND WANT TO TURN IT INTO A',30.80,30.90,30.98,31.08,31.24,31.34,31.48),0,84,maxw=880,**f),Z(e('SUSTAINABLE',31.60,k=N),0,165,maxw=880,**f),Z(e('BUSINESS',31.92,c=ORG,k=X),0,220,maxw=880,**f),bottom=720)
# the shutter
f=dict(ref=34.5,wall=FAS);add(230,14,Z(u('آج ہی',32.78,33.06)+e('FREE',34.54,c=ORG,k=X),0,172,maxw=860,**f),Z(e('SIGN UP',34.72,34.90,k=E)+u('کریں',35.02),0,172,maxw=860,**f),bottom=730)
def light(T,k):
    s=shot(T)
    if k=='full':return 1.
    if k=='dim':return .72
    if k=='sign':
        t=T-18.96;return .25 if t<0 else .9 if t<.05 else .4 if t<.10 else 1.
    if s=='A':return .40+.60*min(1,bulb_on(T))
    return 1.
