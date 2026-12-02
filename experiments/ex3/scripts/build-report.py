from pathlib import Path
from copy import deepcopy
import hashlib, json, zipfile
from PIL import Image
from docx import Document
from docx.table import Table
from docx.shared import Inches, Pt
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_CELL_VERTICAL_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
R=Path(__file__).resolve().parents[3]
E=R/'experiments/ex3'; T=R/'tmp/pdfs/ex3/report'; T.mkdir(parents=True,exist_ok=True)
ref=R/'tmp/pdfs/ex1-template/实验报告模板.docx'
doc=Document(ref); template=deepcopy(doc.tables[0]._tbl); body=doc._element.body
hsh=hashlib.sha256((R/'experiments/实验报告模板.doc').read_bytes()).hexdigest()
for el in list(body):
    if el.tag!=qn('w:sectPr') and el not in [doc.paragraphs[0]._p,doc.paragraphs[1]._p,doc.paragraphs[2]._p,doc.tables[0]._tbl]:body.remove(el)
t=doc.tables[0]
for tr in list(t._tbl.tr_lst)[4:]:t._tbl.remove(tr)
def fmt(p,bold=False,size=10.5,align=WD_ALIGN_PARAGRAPH.LEFT):
    pp=p._p.get_or_add_pPr();snap=OxmlElement('w:snapToGrid');snap.set(qn('w:val'),'false');pp.append(snap)
    pf=p.paragraph_format;pf.space_before=Pt(0);pf.space_after=Pt(5);pf.line_spacing=Pt(15)
    pf.first_line_indent=Pt(0);pf.left_indent=Pt(0);pf.right_indent=Pt(0);pf.keep_with_next=False;pf.keep_together=False
    p.alignment=align
    for r in p.runs:
        r.font.name='Times New Roman';r.font.size=Pt(size);r.bold=bold
        r._r.get_or_add_rPr().get_or_add_rFonts().set(qn('w:eastAsia'),'Songti SC')
    return p
def clear(c):
    for el in list(c._tc):
        if el.tag!=qn('w:tcPr'):c._tc.remove(el)
    c.add_paragraph();c.vertical_alignment=WD_CELL_VERTICAL_ALIGNMENT.TOP
    mar=OxmlElement('w:tcMar')
    for tag,v in [('top',90),('bottom',80),('left',100),('right',100)]:
        el=OxmlElement('w:'+tag);el.set(qn('w:w'),str(v));el.set(qn('w:type'),'dxa');mar.append(el)
    c._tc.get_or_add_tcPr().append(mar)
def para(c,text,bold=False,size=10.5):
    p=c.paragraphs[0] if len(c.paragraphs)==1 and not c.paragraphs[0].text and len(c.paragraphs[0]._p)==0 else c.add_paragraph()
    p.add_run(text);return fmt(p,bold,size)
def fill(c,lines):
    clear(c)
    for s in lines:para(c,s)
def clean(row):
    pr=row._tr.get_or_add_trPr()
    for el in list(pr):
        if el.tag in [qn('w:trHeight'),qn('w:cantSplit')]:pr.remove(el)
def page(label,title):
    p=doc.add_paragraph();p.paragraph_format.page_break_before=True;p.paragraph_format.space_after=Pt(0);p.paragraph_format.line_spacing=Pt(1);p.add_run().font.size=Pt(1)
    el=deepcopy(template)
    for tr in list(el.tr_lst):el.remove(tr)
    el.append(deepcopy(template.tr_lst[4]));body.insert(len(body)-1,el)
    tt=Table(el,doc._body);row=tt.rows[0];clean(row)
    for c in [row.cells[0],row.cells[1]]:clear(c)
    para(row.cells[0],label);row.cells[0].vertical_alignment=WD_CELL_VERTICAL_ALIGNMENT.CENTER
    for p in row.cells[0].paragraphs:fmt(p,align=WD_ALIGN_PARAGRAPH.CENTER)
    c=row.cells[1];para(c,title,True,11);return tt,c
fig=0
def pic(c,name,caption,crop=None,width=4.65):
    global fig
    src=E/'evidence'/name; im=Image.open(src).convert('RGB')
    if crop:im=im.crop(crop)
    out=T/(src.stem+'.png');im.save(out)
    p=c.add_paragraph();fmt(p,align=WD_ALIGN_PARAGRAPH.CENTER);p.paragraph_format.line_spacing=1;p.paragraph_format.keep_with_next=True
    shape=p.add_run().add_picture(str(out),width=Inches(width));shape._inline.docPr.set('descr',caption);fig+=1
    p=para(c,f'图{fig} {caption}',size=9);p.alignment=WD_ALIGN_PARAGRAPH.CENTER
def qa(c,n,q,a):
    p=para(c,f'{n}. {q}',True);p.paragraph_format.keep_with_next=True;para(c,a)
def mono(c,s):
    p=para(c,s,size=9)
    for r in p.runs:r.font.name='Menlo'

def grid(c,headers,rows,widths):
    tab=c.add_table(rows=1, cols=len(headers));tab.autofit=False
    for j,w in enumerate(widths):tab.columns[j].width=Inches(w)
    for j,v in enumerate(headers):tab.rows[0].cells[j].text=str(v)
    for vals in rows:
        row=tab.add_row()
        for j,v in enumerate(vals):row.cells[j].text=str(v)
    for i,row in enumerate(tab.rows):
        clean(row)
        for j,cell in enumerate(row.cells):
            cell.width=Inches(widths[j]);cell.vertical_alignment=WD_CELL_VERTICAL_ALIGNMENT.CENTER
            for p in cell.paragraphs:
                fmt(p,i==0,9.5,WD_ALIGN_PARAGRAPH.CENTER);p.paragraph_format.space_after=Pt(2);p.paragraph_format.space_before=Pt(2);p.paragraph_format.line_spacing=Pt(13)
            pr=cell._tc.get_or_add_tcPr();b=OxmlElement('w:tcBorders')
            for tag in ['top','left','bottom','right']:
                el=OxmlElement('w:'+tag);el.set(qn('w:val'),'single');el.set(qn('w:sz'),'4');el.set(qn('w:color'),'D9D9D9');b.append(el)
            pr.append(b)
            if i==0:
                sh=OxmlElement('w:shd');sh.set(qn('w:fill'),'EEEEEE');pr.append(sh)
    p=tab._tbl.getnext()
    if p is not None and p.tag==qn('w:p'):
        from docx.text.paragraph import Paragraph
        p=Paragraph(p,c);fmt(p,size=1);p.paragraph_format.line_spacing=Pt(1);p.paragraph_format.space_after=Pt(0)

p=doc.paragraphs[2];p.text='学号：2023141220023  姓名：易治行\n专业：计算机科学与技术  班级：102班  第8周';fmt(p)
fill(t.cell(0,1),['计算机网络']);fill(t.cell(0,3),[''])
fill(t.cell(1,1),['实验3 UDP协议分析与TCP连接管理']);fill(t.cell(1,3),['2026年10月29日'])
fill(t.cell(2,1),['1. 使用Wireshark捕获未分片的IPv4 UDP请求与响应，分析首部字段、原始字节、长度关系及校验和伪首部。','2. 通过浏览器上传alice.txt，识别同一TCP连接的端点、三次握手、MSS、接收窗口与窗口缩放选项。','3. 分析连续上传报文段的序号与有效载荷长度、ACK确认关系和RTT，验证双方FIN及相应ACK构成的正常释放过程。'])
fill(t.cell(3,1),['硬件与系统：Apple M2 Mac，macOS 27.0.1；Wi-Fi接口en0，MTU为1500。','抓包：Wireshark自带dumpcap 4.6.9；解析：TShark 4.6.9；截图：Wireshark 4.4.14。浏览器：Google Chrome for Testing 153.0.8010.12。','客户端IPv4：172.20.10.3；DNS服务器：223.5.5.5:53；TCP实验服务器：gaia.cs.umass.edu，128.119.245.12:80。','实验文件：alice.txt，152138字节。正式TCP上传端口54937；分析文件ex3-analysis.pcapng，共191帧，tcp.stream == 0。'])
for row in t.rows:
    clean(row)
    for cell in row.cells:cell.vertical_alignment=WD_CELL_VERTICAL_ALIGNMENT.CENTER

_,c=page('实验内容\n（步骤和方法）','一 实验操作与分析依据')
para(c,'先下载alice.txt，再在en0启动Wireshark的dumpcap捕获。UDP部分执行指定解析器的A查询：')
mono(c,'dig @223.5.5.5 www.baidu.com A +tries=1 +time=4')
para(c,'TCP部分打开指导书中的HTTP上传页，选择alice.txt并点击Upload alice.txt file。收到成功响应后继续捕获，通过浏览器应用菜单正常退出，确认FIN及ACK齐全后结束。图1是最终上传结果页恢复后的显示，抓包中的最终响应为第184帧HTTP 200 OK。')
pic(c,'final/upload-complete-page.png','浏览器上传完成页面局部',(0,0,1400,465))
para(c,'本机浏览器原先经系统代理访问，首轮无法在目标服务器过滤条件下看到浏览器连接。正式复测临时将gaia.cs.umass.edu加入代理例外，结束后恢复原列表；预实验中的RST或不完整关闭连接未用于下文分析。')
para(c,'从原始捕获中选出UDP完整事务，以及一次包含握手、上传、HTTP成功响应和正常关闭的TCP流，保留原始字节与时间戳，合并为evidence/final/ex3-analysis.pcapng。第1、2帧为UDP，后续第3—191帧为同一上传连接；原始捕获另外保留。')
para(c,'以下帧号均对应这一分析文件。TCP序号统一采用Wireshark相对序号。通过重组客户端载荷验证上传文件与本地alice.txt逐字节一致；HTTP首部和multipart边界不计入文件本身的152138字节。')

_,c=page('数据记录\n和计算','二 任务1 UDP首部与长度')
pic(c,'final/udp-header.png','第1帧UDP首部与原始十六进制字节',(0,575,860,1085))
qa(c,1,'UDP首部包含哪些字段 字节数及十六进制编码分别是什么','第1帧UDP从以太网帧偏移0x22开始。四个字段各2字节，总首部长度为2×4=8字节，原始字节按网络字节序读取，见图2和下表。')
grid(c,['字段','字节数','十六进制','实际值'],[['Source Port',2,'fb e3',64483],['Destination Port',2,'00 35',53],['Length',2,'00 32',50],['Checksum',2,'d3 bc','0xd3bc']],[1.45,.6,1.15,1.35])
qa(c,2,'Length表示哪一部分长度 如何用实际字节验证','Length包括UDP首部和UDP数据，不包括IPv4首部。第1帧Length=0x0032=50字节，UDP payload=42字节，因此8+42=50。链路层帧长84字节也满足14字节以太网首部+20字节IPv4首部+50字节UDP。')
qa(c,3,'IPv4总长度 首部长度和UDP Length分别是多少 有何关系','第1帧IPv4 Total Length=70（0x0046），IHL=5，即5×4=20字节；UDP Length=50。未分片时70=20+50。MF=0且Fragment Offset=0，所选报文没有发生IPv4分片，见图3。')

_,c=page('（接上）\n数据记录','二 任务1 UDP字段范围与伪首部')
pic(c,'final/udp-request.png','第1帧IPv4长度与Protocol字段',(0,575,860,945))
qa(c,4,'仅按UDP Length字段与首部长度计算 UDP数据最多多少字节','Length为16位无符号字段，最大为2^16−1=65535字节。减去固定8字节首部，得到65535−8=65527字节。此题只按UDP字段范围计算；若再受到普通IPv4总长度65535及20字节IPv4首部限制，最大UDP数据为65507字节。')
qa(c,5,'UDP源端口字段能表示的最大端口号是多少','源端口占2字节，即16位，其最大可表示数为2^16−1=65535。第1帧的0xfbe3=64483落在这一范围内。字段取值范围与某个端口是否允许应用使用是两个问题。')
qa(c,6,'外层IPv4的Protocol名称 编号及原始字节是什么','图3显示Protocol: UDP (17)，十进制17对应十六进制0x11。IPv4首部中该字段位于相对偏移9；加上14字节以太网首部后，对应整帧偏移0x17处的单字节11。')
qa(c,7,'请求响应的地址和端口如何对应 配对依据是什么','第1帧172.20.10.3:64483 → 223.5.5.5:53；第2帧223.5.5.5:53 → 172.20.10.3:64483。两端IP和端口恰好反向。DNS事务ID同为0xc947，问题均为www.baidu.com的A记录，且第2帧Request In指向第1帧，可确认是同一事务。')
qa(c,8,'UDP校验和为何需要伪首部 包含什么 是否随UDP首部传输','伪首部把源IPv4地址、目的IPv4地址、1字节全零、协议号17和2字节UDP长度纳入校验，避免仅校验数据而漏检错投地址或上层协议的情况。伪首部12字节，只在计算时构造，不作为UDP首部的一部分发送。校验覆盖伪首部、UDP首部和数据；奇数字节时末尾补零只用于计算。')

_,c=page('（接上）\n数据记录','二 任务1 请求与响应对比')
pic(c,'final/udp-response.png','第2帧UDP响应首部与原始字节',(0,575,860,1140))
qa(c,9,'UDP请求与响应间隔是多少 包含哪些开销','请求时间为12:48:32.381143，响应为12:48:32.406701。两者相减为0.025558秒，即25.558 ms。该时间包含请求与响应在网络中的传播、发送、排队和转发处理，以及DNS服务器和本机协议栈处理等开销，不能当作单程传播时延。')
qa(c,10,'请求响应的UDP Length及数据长度是否相同','请求Length=50，数据50−8=42字节；响应Length=96，数据96−8=88字节，长度不相同。响应比请求多46字节，携带CNAME www.a.shifen.com及其A地址183.2.172.177等回答，见图4。')
grid(c,['项目','请求 第1帧','响应 第2帧'],[['IPv4总长度',70,116],['IPv4首部长度',20,20],['UDP Length',50,96],['UDP数据长度',42,88],['Checksum','0xd3bc','0x0000']],[1.7,1.4,1.45])
para(c,'补充校验：启用TShark的UDP校验验证后，第1帧校验和状态为Good。第2帧Checksum=0x0000，Wireshark显示Not present；在IPv4 UDP中这表示未提供UDP校验和，不应写成“响应校验错误”。')

_,c=page('（接上）\n数据记录','三 任务2 上传端点与三次握手')
qa(c,11,'客户端 服务器的IP和端口分别是什么 哪一方发起连接','客户端为172.20.10.3:54937，服务器为128.119.245.12:80，服务器域名为gaia.cs.umass.edu。第3帧由客户端发送SYN，因此客户端主动发起连接。分析文件的流号为tcp.stream == 0。')
pic(c,'final/handshake-list.png','第3—5帧三次握手的端点与标志',(0,135,1500,285))
qa(c,12,'三次握手中Seq Ack SYN和ACK标志分别是多少','以相对序号列于下表。第3帧ACK标志为0，虽然原始确认号字段为0，但此时确认号没有有效确认语义。SYN各占用一个序号，因此双方发送SYN后的下一个序号均为1。')
grid(c,['帧号','方向','Seq','Ack','SYN','ACK'],[[3,'客户端→服务器',0,0,1,0],[4,'服务器→客户端',0,1,1,1],[5,'客户端→服务器',1,1,0,1]],[.45,1.55,.65,.65,.65,.6])
para(c,'第3帧时间13:19:32.892780；第4帧13:19:33.195573；第5帧13:19:33.195746。三者TCP有效载荷长度均为0。客户端初始原始序号为1451883432，服务器为3416295564；后续表格和截图仍统一使用相对序号。')
para(c,'MSS、Window和Window Scale是在SYN及SYN ACK中读取的实际通告值，具体展开证据见图6、图7。')

_,c=page('（接上）\n数据记录','三 任务2 MSS与接收窗口')
qa(c,13,'客户端与服务器分别通告多大的MSS','第3帧客户端MSS=1460字节；第4帧服务器MSS=1360字节。MSS表示本端愿意接收的单个TCP段的最大TCP数据长度，不包含IP及TCP首部。因服务器通告1360，后续客户端上传的满载数据段为1360字节。')
pic(c,'final/syn-options.png','第3帧客户端Window及MSS 窗口缩放等选项',(90,440,920,840))
pic(c,'final/synack-options.png','第4帧服务器Window及MSS 窗口缩放等选项',(90,435,920,825))
qa(c,14,'双方握手的Window值及Window Scale值是什么','SYN的原始Window=65535，Window Scale移位数6，对应2^6=64；SYN ACK的原始Window=64240，移位数7，对应2^7=128。SYN和SYN ACK本身的窗口值不应用缩放，不能将握手窗口直接乘倍率。协商后，第三次握手客户端Window=4096，计算窗口为4096×64=262144字节；第16帧服务端Window=497，计算窗口为497×128=63616字节。')

_,c=page('（接上）\n数据记录','四 任务3 上传请求与文件内容')
qa(c,15,'追踪TCP流能看到什么请求方法 文件名和文件内容','在Wireshark选择Analyze → Follow → TCP Stream，流号0以ASCII显示。请求为POST /wireshark-labs/lab3-1-reply.htm HTTP/1.1；Content-Disposition包含name="file"和filename="alice.txt"；文件类型为text/plain。正文能看到ALICE\'S ADVENTURES IN WONDERLAND、Lewis Carroll及第一章Down the Rabbit-Hole等内容，见图8。')
pic(c,'final/follow-request.png','实际上传流中的POST 文件名与Alice正文',(40,95,1374,910))
para(c,'HTTP请求在第145帧完成重组，Content-Length=152321字节，它是multipart请求体长度，包含文件及表单封装；客户端整个HTTP请求的TCP数据共153034字节，还包含713字节HTTP首部。它们均不等于alice.txt本身的152138字节。')
para(c,'第184帧为HTTP/1.1 200 OK，响应Content-Length=418，正文包含Congratulations及上传完成提示。最终连接的客户端数据重组后能逐字节提取原文件，验证传输内容一致。')

_,c=page('（接上）\n数据记录','四 任务3 首部长度与序号变化')
qa(c,16,'握手报文与上传数据段的TCP首部长度及选项有何不同','选第3帧SYN和第6帧上传段对比。第3帧首部44字节，其中基本首部20字节、选项及填充24字节，包含MSS、Window Scale、Timestamps、SACK Permitted、NOP和EOL。第6帧首部20字节，无TCP选项，见图6和图9。服务器SYN ACK没有回送Timestamps选项，本次普通上传段因此未携带时间戳选项。')
pic(c,'final/data-header.png','第6帧上传段的Seq Len及20字节TCP首部',(40,95,1020,650))
qa(c,17,'三个连续上传数据段的Seq与TCP Len是多少 序号如何变化','选取连续第6、7、8帧，三帧方向均为客户端到服务器。第6帧包含HTTP请求首部，也是上传请求的起始数据段。')
grid(c,['帧号','Seq','TCP Len','下一Seq'],[[6,1,713,714],[7,714,1360,2074],[8,2074,1360,3434]],[.6,1.15,1.45,1.35])
para(c,'计算：1+713=714；714+1360=2074；2074+1360=3434。TCP数据按字节编号，下一段的序号等于上一段Seq加有效载荷长度；首部长度、IP长度和链路层帧长不参与这一加法。原始列表见图10。')
pic(c,'final/data-list.png','第6—8帧连续上传的Seq与TCP Len',(0,135,1500,285))

_,c=page('（接上）\n数据记录','四 任务3 ACK确认关系与RTT')
qa(c,18,'所选数据段对应的确认号是多少 确认了哪些数据','选第6帧与第16帧。第6帧Seq=1、TCP Len=713，覆盖相对序号1—713。第16帧服务器ACK=714，表示截至713的连续字节已收到，下一期待字节为714。它并不表示确认了714个数据字节，也不是仅确认一个分组编号。Wireshark明确标注第16帧This is an ACK to the segment in frame: 6，见图11。')
pic(c,'final/ack-rtt.png','第16帧确认第6帧的Ack number与RTT',(40,95,1040,790))
qa(c,19,'上述确认报文中Wireshark给出的RTT是多少','第16帧tcp.analysis.ack_rtt=0.300847000秒，即300.847 ms。用同一组报文时间验证：13:19:33.499839−13:19:33.198992=0.300847秒，与Wireshark值一致。')
para(c,'该值是第6帧数据发送到第16帧ACK返回的样本RTT，包含网络往返与ACK生成等开销。图11另列的iRTT=0.302966000秒属于握手测得的初始RTT，不能替代本题的数据段确认RTT。')

_,c=page('（接上）\n数据记录','五 任务4 TCP连接正常释放')
qa(c,20,'哪一方先关闭 释放报文的方向 标志和Seq Ack是什么 是否合并发送','服务器先在第188帧发送FIN。之后客户端第189帧单独确认服务器FIN，再于第190帧发送自己的FIN，服务器第191帧给出最后ACK。四帧属于同一上传连接，均不含数据，且没有RST，见图12与下表。')
pic(c,'final/close-list.png','同一上传流第188—191帧完整正常释放',(0,135,1500,315))
grid(c,['帧号','方向','FIN','ACK','Seq','Ack'],[[188,'服务器→客户端',1,1,781,153035],[189,'客户端→服务器',0,1,153035,782],[190,'客户端→服务器',1,1,153035,782],[191,'服务器→客户端',0,1,782,153036]],[.5,1.35,.45,.45,.9,.9])
para(c,'第188帧FIN占用服务器序号781，因此第189帧Ack=781+1=782。第190帧FIN占用客户端序号153035，因此第191帧Ack=153035+1=153036。FIN即使不携带数据也消耗一个序号。')
para(c,'时间顺序：第188帧13:19:39.522091；第189帧13:19:39.522233；第190帧13:20:00.780674；第191帧13:20:01.091651。服务器先结束发送方向，客户端先确认并暂时保持另一方向，正常退出浏览器后再发送自己的FIN。')
para(c,'本次对服务器FIN的确认（第189帧）与客户端自身关闭（第190帧）分开发送，未合并为一个报文。因此实际为四次挥手。第188和190帧同时置FIN与ACK，只表明FIN报文还携带有效确认号，并不等于将第189、190两步合并。')

tt,c=page('结 论\n（结 果）','实验结果')
para(c,'1. 通过真实DNS事务确认UDP固定首部为8字节，四字段各2字节；请求满足IPv4总长70=20+50、UDP长度50=8+42，响应满足116=20+96、96=8+88。请求响应间隔为25.558 ms。')
para(c,'2. 完成152138字节alice.txt的浏览器上传，确认客户端172.20.10.3:54937与服务器128.119.245.12:80之间第3—5帧三次握手；MSS分别为1460与1360，窗口缩放分别为6与7。')
para(c,'3. 连续上传段序号按TCP有效载荷长度推进；第6帧Seq=1、Len=713，第16帧Ack=714，Wireshark明确关联两帧，确认样本RTT为300.847 ms。')
para(c,'4. 同一上传流第188—191帧完成四次挥手，服务器先发起关闭，双方FIN均使序号加1并得到确认。完整流没有RST，重组文件与本地文件逐字节一致。')
def appendrow(index,label):
    el=deepcopy(template.tr_lst[index]);tt._tbl.append(el);row=tt.rows[-1];clean(row)
    for cell in [row.cells[0],row.cells[1]]:clear(cell)
    para(row.cells[0],label);row.cells[0].vertical_alignment=WD_CELL_VERTICAL_ALIGNMENT.CENTER
    for p in row.cells[0].paragraphs:fmt(p,align=WD_ALIGN_PARAGRAPH.CENTER)
    return row.cells[1]
c=appendrow(8,'小 结')
para(c,'本次实验最关键的是让报文与实际操作对应。浏览器经过代理时，只筛选服务器IP会漏掉上传；应先核对实际接口、代理路径和TCP端点。上传完成不等于连接已经正常释放，需要继续看到双方FIN及相应ACK。')
para(c,'分析时应区分UDP数据与UDP总长、TCP有效载荷与帧长、原始窗口与缩放窗口、原始序号与相对序号。ACK与RTT须使用Wireshark明确关联的同一组报文，不能任意选取相邻分组。')
c=appendrow(9,'指导老师\n评 议');para(c,'\n\n成绩评定：                 指导教师签名：')
doc.core_properties.author='易治行';doc.core_properties.title='实验3 UDP协议分析与TCP连接管理 实验报告'
out=E/'03_实验3_易治行_2023141220023.docx';doc.save(out)
editable={'word/document.xml','word/_rels/document.xml.rels','[Content_Types].xml','docProps/core.xml'}
with zipfile.ZipFile(ref) as src, zipfile.ZipFile(out) as made:
    parts={n:made.read(n) for n in made.namelist()}
    for n in src.namelist():
        if n not in editable:parts[n]=src.read(n)
with zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED) as fixed:
    for n,data in parts.items():fixed.writestr(n,data)
assert hashlib.sha256((R/'experiments/实验报告模板.doc').read_bytes()).hexdigest()==hsh
print(json.dumps({'docx':str(out),'figures':fig},ensure_ascii=False))

