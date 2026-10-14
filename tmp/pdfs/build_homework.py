import csv, math, re
from pathlib import Path
from xml.sax.saxutils import escape
from reportlab.pdfgen import canvas
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak, Flowable
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

ROOT=Path.cwd(); BASE=ROOT/'downloads/1151_數值分析_365990'; OUT=ROOT/'output/pdf'
pdfmetrics.registerFont(TTFont('CJK','/System/Library/Fonts/Supplemental/Arial Unicode.ttf'))
styles={
'body':ParagraphStyle('body',fontName='CJK',fontSize=10,leading=16,spaceAfter=9,wordWrap='CJK'),
'h1':ParagraphStyle('h1',fontName='CJK',fontSize=20,leading=28,spaceAfter=16,textColor=colors.HexColor('#183451')),
'h2':ParagraphStyle('h2',fontName='CJK',fontSize=13,leading=20,spaceBefore=10,spaceAfter=10,textColor=colors.HexColor('#183451'),keepWithNext=True),
'cell':ParagraphStyle('cell',fontName='CJK',fontSize=8,leading=12,wordWrap='CJK'),
}
def para(t,kind='body'):return Paragraph(escape(t),styles[kind])
def tab(rows,widths=None):
    data=[[para(str(c),'cell') for c in row] for row in rows]
    t=Table(data,colWidths=widths or [499/len(rows[0])]*len(rows[0]),repeatRows=1,hAlign='LEFT')
    t.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),colors.HexColor('#e7eef5')),('VALIGN',(0,0),(-1,-1),'MIDDLE'),('ROWBACKGROUNDS',(0,1),(-1,-1),[colors.white,colors.HexColor('#f5f7fa')]),('LINEBELOW',(0,0),(-1,0),0.7,colors.HexColor('#8499ad')),('BOTTOMPADDING',(0,0),(-1,-1),6),('TOPPADDING',(0,0),(-1,-1),6)]))
    return t

class ErrorPlot(Flowable):
    width=499; height=280
    def __init__(self,rows):Flowable.__init__(self);self.rows=rows;self.width=499;self.height=280
    def draw(self):
        c=self.canv; x0,y0,w,h=60,45,415,200
        errs=[float(r['percent_error']) for r in self.rows]; lo=math.floor(math.log10(min(errs))); hi=math.ceil(math.log10(max(errs)))
        X=lambda n:x0+w*(math.log2(n)-3)/7
        Y=lambda e:y0+h*(math.log10(e)-lo)/(hi-lo)
        c.setFont('CJK',8)
        for r in self.rows:
            x=X(int(r['n']));c.setStrokeColor(colors.HexColor('#dddddd'));c.line(x,y0,x,y0+h);c.setFillColor(colors.black);c.drawCentredString(x,y0-15,r['n'])
        for k in range(lo,hi+1):
            y=Y(10**k);c.setStrokeColor(colors.HexColor('#dddddd'));c.line(x0,y,x0+w,y);c.setFillColor(colors.black);c.drawRightString(x0-8,y-3,f'1e{k}')
        c.setStrokeColor(colors.HexColor('#2563eb'));c.setLineWidth(2);p=c.beginPath()
        for i,r in enumerate(self.rows):
            x,y=X(int(r['n'])),Y(float(r['percent_error']));p.moveTo(x,y) if i==0 else p.lineTo(x,y)
        c.drawPath(p)
        for r in self.rows:c.circle(X(int(r['n'])),Y(float(r['percent_error'])),2.5,stroke=1,fill=0)
        c.setFillColor(colors.black);c.setFont('CJK',9);c.drawCentredString(x0+w/2,10,'分段數 n（對數尺度）')
        c.saveState();c.translate(12,y0+h/2);c.rotate(90);c.drawCentredString(0,0,'誤差 %（對數尺度）');c.restoreState()
        c.drawCentredString(x0+w/2,265,'梯形法誤差的 log-log 圖')

def csvrows(p):return list(csv.DictReader(p.open(encoding='utf-8-sig')))
def fmt(v):return f'{float(v):.8g}' if v else '-'
def mdcontent(text,plot=None):
    flow=[];lines=text.splitlines();i=0
    while i<len(lines):
        s=lines[i].strip()
        if not s:i+=1;continue
        if s.startswith('|'):
            block=[]
            while i<len(lines) and lines[i].strip().startswith('|'):
                cells=[v.strip() for v in lines[i].strip().strip('|').split('|')]
                if not all(re.fullmatch('[-:]+',v) for v in cells):block.append(cells)
                i+=1
            flow.extend([tab(block),Spacer(1,12)]);continue
        if s.startswith('!['):
            if plot:flow.extend([ErrorPlot(plot),Spacer(1,10)])
        elif s.startswith('## '):
            if '第 2 題' in s:flow.append(PageBreak())
            flow.append(para(s[3:],'h2'))
        elif s.startswith('# '):flow.append(para(s[2:],'h1'))
        elif s.startswith('執行：'):pass
        else:flow.append(para(s.replace('`','')))
        i+=1
    return flow

def footer(c,doc):
    c.setFont('CJK',8);c.setFillColor(colors.HexColor('#64748b'));c.drawString(48,27,'數值分析 | Python 計算結果');c.drawRightString(A4[0]-48,27,str(doc.page))
def build(name,flow):
    doc=SimpleDocTemplate(str(OUT/name),pagesize=A4,rightMargin=48,leftMargin=48,topMargin=42,bottomMargin=45,title=name.removesuffix('.pdf'),author='')
    doc.build(flow,onFirstPage=footer,onLaterPages=footer)

text=(BASE/'Hw2/hw2_solution.md').read_text().replace('完整逐點結果見 CSV。','完整逐點結果見後附表。')
f=mdcontent(text)
for n in (10,100):
    f.extend([PageBreak(),para(f'附表：{n} 個網格點的逐點結果','h2'),para('表中誤差為絕對誤差；只列區間內可使用中央差分的節點。數值以 8 位有效數字呈現。')])
    rows=csvrows(BASE/f'Hw2/hw2_{n}_points.csv')
    data=[['x','一階近似','一階解析','一階誤差','二階近似','二階解析','二階誤差']]
    data += [[fmt(r[k]) for k in ('x','central_d1','exact_d1','abs_error_d1','central_d2','exact_d2','abs_error_d2')] for r in rows]
    f.append(tab(data))
build('Hw2_results.pdf',f)
text=(BASE/'Hw3/hw3_solution.md').read_text().replace('所有 n 的結果見 CSV。','其他 n 的結果見後附表。')
f=mdcontent(text,csvrows(BASE/'Hw3/hw3_q2_results.csv'))
f.extend([PageBreak(),para('附表：Q1 各分段數的完整比較','h2'),para('矩形法使用中點。以下均以 exp(4)−1 計算誤差。')])
labels={'Rectangle (midpoint)':'中點矩形','Trapezoidal':'梯形','Simpson':'Simpson','End-corrected trapezoidal':'端點修正梯形'}
rows=csvrows(BASE/'Hw3/hw3_q1_results.csv')
data=[['n','方法','積分值','絕對誤差','誤差 (%)']]+[[r['n'],labels[r['method']],fmt(r['integral']),fmt(r['absolute_error']),fmt(r['percent_error'])] for r in rows]
t=tab(data,[36,116,121,113,113]);t.setStyle(TableStyle([("TOPPADDING",(0,0),(-1,-1),4),("BOTTOMPADDING",(0,0),(-1,-1),4)]));f.append(t)
build('Hw3_results.pdf',f)
print('Built both PDFs')
