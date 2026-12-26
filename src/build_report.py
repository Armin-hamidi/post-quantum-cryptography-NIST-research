"""Build the illustrated PDF from report.md and the archived reference CSVs."""
import csv, re, math, tempfile, html
from pathlib import Path
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak, Image, KeepTogether
from reportlab.graphics.shapes import Drawing, Rect, String, Line, Circle, Polygon
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
ROOT=Path(__file__).resolve().parents[1]
NAVY=colors.HexColor('#142E45'); TEAL=colors.HexColor('#007C83'); INK=colors.HexColor('#203242'); MUTED=colors.HexColor('#54697B'); PALE=colors.HexColor('#EAF3F3'); RULE=colors.HexColor('#D6E1E5')
def readcsv(p):
    with p.open() as f:return list(csv.DictReader(f))
params=readcsv(ROOT/'data/parameters.csv'); summ=readcsv(ROOT/'results/reference/summary.csv'); med={(r['algorithm'],r['operation']):float(r['median_ms']) for r in summ}
styles=getSampleStyleSheet()
for name, kwargs in {
    'BodyX':dict(fontName='Helvetica',fontSize=11,leading=15.5,textColor=INK,spaceAfter=8),
    'H1X':dict(fontName='Helvetica-Bold',fontSize=21,leading=25,textColor=NAVY,spaceAfter=14),
    'H2X':dict(fontName='Helvetica-Bold',fontSize=12.8,leading=16,textColor=TEAL,spaceBefore=5,spaceAfter=7),
    'CellX':dict(fontName='Helvetica',fontSize=8.4,leading=11,textColor=INK),
    'HeadX':dict(fontName='Helvetica-Bold',fontSize=8.4,leading=11,textColor=colors.white),
    'CaptionX':dict(fontName='Helvetica',fontSize=8.5,leading=11,textColor=MUTED,spaceAfter=9,spaceBefore=4),
    'CoverX':dict(fontName='Helvetica-Bold',fontSize=39,leading=44,textColor=NAVY,spaceAfter=18),
    'DeckX':dict(fontName='Helvetica',fontSize=16,leading=22,textColor=MUTED,spaceAfter=18),
}.items(): styles.add(ParagraphStyle(name,**kwargs))
def formattext(s):
    s=html.escape(s.replace('İ','I').replace('×','x').replace('→','->'))
    s=re.sub(r'\*\*(.*?)\*\*',r'<b>\1</b>',s)
    s=re.sub(r'`(.*?)`',r'<font name="Courier" size="9">\1</font>',s)
    return s
def p(s,style='BodyX'): return Paragraph(formattext(s),styles[style])
def table(rows,widths=None):
    n=len(rows[0]); widths=widths or [485/n]*n
    cells=[[p(str(x),'HeadX' if i==0 else 'CellX') for x in row] for i,row in enumerate(rows)]
    t=Table(cells,colWidths=widths,repeatRows=1,hAlign='LEFT'); t.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),NAVY),('ROWBACKGROUNDS',(0,1),(-1,-1),[colors.white,PALE]),('VALIGN',(0,0),(-1,-1),'TOP'),('LEFTPADDING',(0,0),(-1,-1),7),('RIGHTPADDING',(0,0),(-1,-1),7),('TOPPADDING',(0,0),(-1,-1),4),('BOTTOMPADDING',(0,0),(-1,-1),4),('LINEBELOW',(0,0),(-1,0),.5,TEAL),('LINEBELOW',(0,-1),(-1,-1),.5,RULE)]));return t

def make_table(kind):
    if kind=='standards': return table([['FIPS','Primitive','Family','Categories'],['203 / ML-KEM','Key encapsulation','Module lattice','1, 3, 5'],['204 / ML-DSA','Digital signatures','Module lattice','2, 3, 5'],['205 / SLH-DSA','Digital signatures','Hash-based','1, 3, 5']],[120,130,130,105])
    if kind in ('kem','mldsa','slh'):
        prefix={'kem':'ML-KEM','mldsa':'ML-DSA','slh':'SLH-DSA'}[kind]
        rows=[['Parameter set','Category','Public B','Private B','Output B']]+[[r['algorithm'],r['nist_category'],r['public_bytes'],r['private_bytes'],r['output_bytes']] for r in params if r['algorithm'].startswith(prefix)]
        return table(rows,[169,68,82,82,84])
    if kind=='sources':return table([['Ref.','Evidence type','Access'],['1–3','Official NIST standards','Publication pages + indexed tables'],['4','ARMv8 empirical study','Full PDF; key sections reviewed'],['5','ScienceDirect record','Unavailable; excluded'],['6','Implementation survey','Public preview only'],['7','Quantum cybersecurity perspective','Indexed text and NIST record']],[54,185,246])
    if kind in ('kemresults','sigresults'):
        iskem=kind=='kemresults'; ops=['keygen','encapsulate','decapsulate'] if iskem else ['keygen','sign','verify']; algs=[r['algorithm'] for r in params if (r['primitive']=='KEM')==iskem and (r['algorithm'],'keygen') in med]
        return table([['Algorithm']+[x.title()+' ms' for x in ops]]+[[a]+[f'{med[a,o]:.2f}' for o in ops] for a in algs],[188,99,99,99])
    if kind=='budget':
        rows=[['Object','Raw bytes','Chunks @ 1200 B','Ideal ms @ 1 Mbit/s']]
        for a in ('ML-KEM-768','ML-DSA-44','ML-DSA-65','SLH-DSA-SHA2-128s','SLH-DSA-SHA2-128f'):
            r=next(r for r in params if r['algorithm']==a); n=int(r['output_bytes'])+(int(r['public_bytes']) if r['primitive']=='KEM' else 0); rows.append([a+(' key + ct' if r['primitive']=='KEM' else ' signature'),n,math.ceil(n/1200),f'{n*.008:.2f}'])
        return table(rows,[206,72,100,107])
    if kind=='glossary':return table([['Term','Meaning'],['PQC','Classical implementations designed against quantum adversaries'],['KEM','Key encapsulation mechanism; establishes shared secret material'],['AEAD','Authenticated encryption with associated data'],['LWE / Module-LWE','Noisy algebraic learning problems in structured settings'],['NTT','Number-theoretic transform for efficient polynomial operations'],['FORS / WOTS+','Hash-based signature building blocks'],['Merkle tree','Hash tree authenticating leaves through a root'],['CCA / EUF-CMA','Chosen-ciphertext security / chosen-message unforgeability'],['Crypto agility','Ability to replace cryptographic dependencies safely'],['FIPS validation','Separate module validation, not just algorithm selection']],[120,365])
    if kind=='decision':return table([['Question','What to investigate'],['Can the bootloader parse the new scheme?','Supported formats, RAM and flash limits'],['How often do we sign?','Release throughput and signing latency'],['How often do we verify?','Device-side time and battery budget'],['How large is the signature?','Manifest size, update transport, storage'],['Can trust anchors be rotated?','Recovery and rollback policy']],[226,259])
    raise ValueError(kind)

def diagram(kind):
    d=Drawing(485,110)
    def box(x,y,w,h,top,sub=''):
        d.add(Rect(x,y,w,h,rx=5,ry=5,strokeColor=RULE,fillColor=PALE));d.add(String(x+w/2,y+h/2+(4 if sub else -3),top,fontName='Helvetica-Bold',fontSize=10,fillColor=NAVY,textAnchor='middle'))
        if sub:d.add(String(x+w/2,y+h/2-9,sub,fontName='Helvetica',fontSize=8,fillColor=MUTED,textAnchor='middle'))
    def arrow(x,y,x2,y2):
        d.add(Line(x,y,x2,y2,strokeColor=TEAL,strokeWidth=1.5)); angle=math.atan2(y2-y,x2-x);d.add(Polygon([x2,y2,x2-7*math.cos(angle-.45),y2-7*math.sin(angle-.45),x2-7*math.cos(angle+.45),y2-7*math.sin(angle+.45)],fillColor=TEAL,strokeColor=TEAL))
    if kind=='timeline':
        for x,t,s in [(4,'Today','Record encrypted traffic'),(173,'Transition','Migrate key establishment'),(342,'Future','Possible quantum attack')]:box(x,34,139,44,t,s)
        arrow(143,56,173,56);arrow(312,56,342,56);d.add(String(242,15,'Confidentiality lifetime may extend beyond migration.',fontSize=9,fillColor=MUTED,textAnchor='middle'))
    elif kind=='lattice':
        for i in range(8):
            for j in range(4):d.add(Circle(22+i*23+j*7,15+j*25,2.4,fillColor=TEAL,strokeColor=None))
        d.add(Circle(113,64,5,fillColor=colors.HexColor('#DB8752'),strokeColor=None));d.add(Line(113,64,120,65,strokeColor=INK,strokeDashArray=[2,2]));box(242,50,235,43,'b = a*s + e mod q','Small error obscures exact relation');d.add(String(242,20,'Illustrative 2D lattice; not ML-KEM geometry.',fontSize=8.4,fillColor=MUTED))
    elif kind=='kem':
        box(4,58,140,38,'Receiver','Generate keypair');box(341,58,140,38,'Sender','Encapsulate with ek');arrow(144,83,341,83);d.add(String(242,89,'public ek',fontSize=8,fillColor=MUTED,textAnchor='middle'));arrow(341,66,144,66);d.add(String(242,54,'ciphertext only',fontSize=8,fillColor=MUTED,textAnchor='middle'));box(4,7,140,35,'Decapsulate','shared secret K');box(341,7,140,35,'Keep secret','shared secret K');arrow(74,58,74,42);arrow(411,58,411,42);d.add(String(242,20,'Matching K; never sent directly',fontSize=9,fillColor=TEAL,textAnchor='middle'))
    elif kind=='signature':
        box(4,34,139,45,'Signer','message + private key');box(173,34,139,45,'Signature','message remains readable');box(342,34,139,45,'Verifier','trusted public key');arrow(143,56,173,56);arrow(312,56,342,56);d.add(String(242,13,'Output: valid or invalid, not plaintext recovery.',fontSize=9,fillColor=MUTED,textAnchor='middle'))
    elif kind=='tree':
        nodes=[(242,90),(143,58),(341,58),(95,20),(191,20),(293,20),(389,20)]
        for i,j in [(0,1),(0,2),(1,3),(1,4),(2,5),(2,6)]:d.add(Line(*nodes[i],*nodes[j],strokeColor=RULE,strokeWidth=2))
        for i,(x,y) in enumerate(nodes):d.add(Circle(x,y,10,fillColor=TEAL if i in (0,1,3) else PALE,strokeColor=TEAL));d.add(String(x,y-3,str(i),fontSize=8,fillColor=colors.white if i in (0,1,3) else NAVY,textAnchor='middle'))
        d.add(String(260,90,'trusted root',fontSize=8,fillColor=MUTED));d.add(String(110,4,'Selected leaf + sibling path recompute the root',fontSize=8.5,fillColor=MUTED))
    else:
        labels=[('Inventory','Select algorithms'),('Test','Measure + validate'),('Analyze','Record limitations')] if kind=='workflow' else [('Discover','Assets + dependencies'),('Pilot','Interop + budgets'),('Roll out','Monitor + recover')]
        for x,(a,b) in zip([4,173,342],labels):box(x,34,139,44,a,b)
        arrow(143,56,173,56);arrow(312,56,342,56)
    return d

def chart(kind,temp):
    fig,ax=plt.subplots(figsize=(7.1,2.1 if kind!='sizes' else 1.8));fig.patch.set_facecolor('white'); ax.set_axisbelow(True);ax.grid(axis='y',alpha=.2);ax.spines[['top','right']].set_visible(False)
    if kind=='sizes':
        names=['ML-DSA-44','ML-DSA-65','ML-DSA-87','SLH 128s','SLH 128f','SLH 256s','SLH 256f']; vals=[2420,3309,4627,7856,17088,29792,49856];ax.bar(names,vals,color=['#007C83']*3+['#517997']*4);ax.set_ylabel('Signature bytes');ax.tick_params(axis='x',labelsize=7)
    else:
        iskem=kind=='kemtime'; names=['ML-KEM-512','ML-KEM-768','ML-KEM-1024'] if iskem else ['ML-DSA-44','ML-DSA-65','ML-DSA-87','SLH 128f','Ed25519','RSA-3072']; algs=names if iskem else ['ML-DSA-44','ML-DSA-65','ML-DSA-87','SLH-DSA-SHA2-128f','ED25519','RSA']; ops=['encapsulate','decapsulate'] if iskem else ['sign','verify'];x=list(range(len(names)))
        for off,op,c in [(-.18,ops[0],'#007C83'),(.18,ops[1],'#517997')]:ax.bar([i+off for i in x],[med[a,op] for a in algs],width=.33,label=op,color=c)
        ax.set_xticks(x,names,fontsize=7.6);ax.set_ylabel('Median CLI ms');ax.legend(frameon=False,fontsize=8,ncol=2)
    ax.tick_params(axis='y',labelsize=8);fig.tight_layout(pad=.7);path=Path(temp)/f'{kind}.png';fig.savefig(path,dpi=180);plt.close(fig);return Image(str(path),width=485,height=145 if kind!='sizes' else 104)

def footer(c,doc):
    w,h=A4;c.setStrokeColor(RULE);c.line(55,43,w-55,43);c.setFont('Helvetica',8);c.setFillColor(MUTED);c.drawString(55,29,'PQC RESEARCH  /  NIST FIPS 203–205');c.drawRightString(w-55,29,f'{doc.page:02d}');
    if doc.page>1:c.setFillColor(TEAL);c.rect(55,h-43,27,3,fill=1,stroke=0);c.setFont('Helvetica-Bold',8);c.drawString(89,h-43,'RESEARCH COMPANION  /  2026')

def main():
    out=ROOT/'docs/research-report.pdf';doc=SimpleDocTemplate(str(out),pagesize=A4,leftMargin=55,rightMargin=55,topMargin=60,bottomMargin=58,title='Cryptography after the quantum transition',author='Armin-hamidi repository contributors')
    story=[Spacer(1,72),p('NIST POST-QUANTUM CRYPTOGRAPHY','H2X'),p('Cryptography after the quantum transition','CoverX'),p('A university-level research and engineering companion','DeckX'),Spacer(1,12),diagram('kem'),Spacer(1,22),table([['STANDARDS','EXPERIMENTS','LEARNING'],['FIPS 203 / 204 / 205','9 measured configurations','Math, case studies and labs']],[161,162,162]),Spacer(1,25),p('Independent educational portfolio  |  December 2026','H2X'),p('Prepared for the Armin-hamidi GitHub research repository. Includes AI-assisted material; review and reproduce before publication or academic submission. Not affiliated with NIST.'),PageBreak(),p('Contents','H1X')]
    sections=(ROOT/'docs/report.md').read_text().split('\n---\n'); titles=['Executive summary and research questions']+[s.strip().splitlines()[0].lstrip('# ') for s in sections[1:]]
    story += [table([['SECTION','PAGE']]+[[t,str(i+3)] for i,t in enumerate(titles)],[430,55]),PageBreak()]
    with tempfile.TemporaryDirectory() as temp:
        for i,section in enumerate(sections):
            for block in re.split(r'\n\s*\n',section.strip()):
                b=block.strip()
                if not b:continue
                if i==0 and b.startswith('# Cryptography after'):continue
                if b.startswith('# '):story.append(p(b[2:],'H1X'))
                elif b.startswith('## '):story.append(p(b[3:],'H1X' if i==0 else 'H2X'))
                elif b.startswith('@table '):story.extend([make_table(b.split()[1]),Spacer(1,8)])
                elif b.startswith('@diagram '):story.extend([diagram(b.split()[1]),Spacer(1,7)])
                elif b.startswith('@chart '):story.extend([chart(b.split()[1],temp),p('Figure: standard-defined sizes.' if b.endswith('sizes') else 'Figure: median of five measured CLI trials; includes startup and I/O.','CaptionX')])
                else:story.append(p(b))
            if i<len(sections)-1:story.append(PageBreak())
        doc.build(story,onFirstPage=footer,onLaterPages=footer)
    print(out)
if __name__=='__main__':main()
