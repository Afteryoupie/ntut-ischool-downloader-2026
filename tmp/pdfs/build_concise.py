from pathlib import Path
source=Path('tmp/pdfs/build_homework.py').read_text()
exec(source[:source.index("text=(BASE/'Hw2")])
styles['body'].fontSize=9
styles['body'].leading=14
styles['body'].spaceAfter=6
styles['h1'].spaceAfter=12
styles['h2'].spaceBefore=8
styles['h2'].spaceAfter=8

class DerivativePlots(Flowable):
    def __init__(self):
        Flowable.__init__(self);self.width=499;self.height=230
    def draw(self):
        c=self.canv
        for j,(key,exact,ymin,ymax,title) in enumerate([('central_d1',lambda x:1/x,.45,1.05,"f′(x)"),('central_d2',lambda x:-1/x**2,-1.05,-.2,"f″(x)")]):
            x0=42+j*250;y0=40;w=195;h=150
            X=lambda x:x0+(x-1)*w
            Y=lambda y:y0+(y-ymin)*h/(ymax-ymin)
            c.setFont('CJK',9);c.setFillColor(colors.black);c.drawCentredString(x0+w/2,210,title)
            c.setStrokeColor(colors.HexColor('#bbb'));c.setLineWidth(.5)
            for x in [1,1.25,1.5,1.75,2]:
                c.setStrokeColor(colors.HexColor('#bbbbbb'))
                c.line(X(x),y0,X(x),y0+h);c.drawCentredString(X(x),y0-14,str(x))
            ticks=[.5,.75,1] if j==0 else [-1,-.75,-.5,-.25]
            for y in ticks:
                c.setStrokeColor(colors.HexColor('#bbbbbb'))
                c.line(x0,Y(y),x0+w,Y(y));c.drawRightString(x0-4,Y(y)-3,str(y))
            series=[([(1+i/200,exact(1+i/200)) for i in range(201)],'#111827',False)]
            for n,col in [(100,'#2563eb'),(10,'#dc2626')]:
                series.append(([(float(r['x']),float(r[key])) for r in csvrows(BASE/f'Hw2/hw2_{n}_points.csv')],col,n==10))
            for pts,col,mark in series:
                c.setStrokeColor(colors.HexColor(col));c.setLineWidth(1);p=c.beginPath()
                for i,(x,y) in enumerate(pts):p.moveTo(X(x),Y(y)) if i==0 else p.lineTo(X(x),Y(y))
                c.drawPath(p)
                if mark:
                    for x,y in pts:c.circle(X(x),Y(y),2,stroke=1,fill=0)
        c.setFont('CJK',9)
        for x,col,label in [(70,'#111827','解析解'),(200,'#2563eb','100 點'),(335,'#dc2626','10 點（圓點）')]:
            c.setStrokeColor(colors.HexColor(col));c.line(x,10,x+20,10);c.setFillColor(colors.black);c.drawString(x+25,7,label)

f=[para('數值分析 Homework 2','h1'),para('(a) 中央差分結果','h2'),para('f(x)=ln(x)，1 ≤ x ≤ 2。取 N 個含端點的等距點，h=1/(N−1)。'),para('f′(x) ≈ [ln(x+h)−ln(x−h)]/(2h)'),para('f″(x) ≈ [ln(x+h)−2ln(x)+ln(x−h)]/h²'),para('N=10：h=1/9；N=100：h=1/99。中央差分只計算內部點。'),DerivativePlots(),para('(b) 與解析解比較','h2'),para('解析解：f′(x)=1/x，f″(x)=−1/x²。')]
summary=[['點數 N','一階最大絕對誤差','二階最大絕對誤差']]
for n in (10,100):
 rows=csvrows(BASE/f'Hw2/hw2_{n}_points.csv');summary.append([n,f"{max(float(r['abs_error_d1']) for r in rows):.6g}",f"{max(float(r['abs_error_d2']) for r in rows):.6g}"])
f.extend([tab(summary),Spacer(1,10),para('100 點的誤差明顯小於 10 點。兩種中央差分的截斷誤差皆為 O(h²)，因此減小步長可提高準確度。')])

labels={'Rectangle (midpoint)':'中點矩形','Trapezoidal':'梯形','Simpson':'Simpson','End-corrected trapezoidal':'端點修正梯形'}
f=[para('數值分析 Homework 3','h1'),para('1. 四種積分法比較','h2'),para('∫₀⁴ exp(x) dx；取 n=8，h=0.5。解析值 exp(4)−1=53.5981500331（題目列值：53.59812）。')]
rows=[r for r in csvrows(BASE/'Hw3/hw3_q1_results.csv') if r['n']=='8']
f.append(tab([['方法','積分值','絕對誤差']]+[[labels[r['method']],f"{float(r['integral']):.8f}",f"{float(r['absolute_error']):.8f}"] for r in rows]))
f.extend([Spacer(1,7),para('誤差以解析值計算。中點矩形與端點修正梯形低估，梯形與 Simpson 高估；本次端點修正梯形最準確。'),para('2. 梯形法積分與誤差','h2'),para('∫₀¹ [100/√(x+0.01)+1/((x−0.3)²+0.001)−π] dx'),para('解析參考值 I=272.4531323160；誤差 (%)=100|Tₙ−I|/|I|。')])
rows=csvrows(BASE/'Hw3/hw3_q2_results.csv')
f.append(tab([['n','梯形積分值','誤差 (%)']]+[[r['n'],f"{float(r['integral']):.8f}",f"{float(r['percent_error']):.6g}"] for r in rows]))
# Draw at the intended size so text retains its natural proportions.
class SmallPlot(ErrorPlot):
 def __init__(self,rows):
  super().__init__(rows);self.height=190
 def draw(self):
  c=self.canv; x0,y0,w,h=60,35,415,125
  errs=[float(r['percent_error']) for r in self.rows]
  lo=math.floor(math.log10(min(errs)));hi=math.ceil(math.log10(max(errs)))
  X=lambda n:x0+w*(math.log2(n)-3)/7
  Y=lambda e:y0+h*(math.log10(e)-lo)/(hi-lo)
  c.setFont('CJK',8);c.setFillColor(colors.black)
  for r in self.rows:
   x=X(int(r['n']));c.setStrokeColor(colors.HexColor('#dddddd'));c.setLineWidth(.5);c.line(x,y0,x,y0+h);c.drawCentredString(x,y0-13,r['n'])
  for k in range(lo,hi+1):
   y=Y(10**k);c.setStrokeColor(colors.HexColor('#dddddd'));c.line(x0,y,x0+w,y);c.drawRightString(x0-8,y-3,f'1e{k}')
  c.setStrokeColor(colors.HexColor('#2563eb'));c.setLineWidth(1.5);p=c.beginPath()
  for i,r in enumerate(self.rows):
   x,y=X(int(r['n'])),Y(float(r['percent_error']));p.moveTo(x,y) if i==0 else p.lineTo(x,y)
  c.drawPath(p)
  for r in self.rows:c.circle(X(int(r['n'])),Y(float(r['percent_error'])),2,stroke=1,fill=0)
  c.setFont('CJK',9);c.drawCentredString(x0+w/2,175,'梯形法誤差的 log-log 圖');c.drawCentredString(x0+w/2,5,'分段數 n（對數尺度）')
  c.saveState();c.translate(15,y0+h/2);c.rotate(90);c.drawCentredString(0,0,'誤差 %（對數尺度）');c.restoreState()
f.extend([SmallPlot(rows),para('粗網格的誤差不單調，與 x=0.3 附近的窄峰有關。細網格下 log-log 斜率趨近 −2，符合梯形法 O(n⁻²)；n=1024 時誤差約 0.001454%。')])
build('Hw3_results.pdf',f)
