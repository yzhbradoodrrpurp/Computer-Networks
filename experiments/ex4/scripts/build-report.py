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
E=R/'experiments/ex4'; T=R/'tmp/pdfs/ex4/report'; T.mkdir(parents=True,exist_ok=True)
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
    if crop:
        assert 0<=crop[0]<crop[2]<=im.width and 0<=crop[1]<crop[3]<=im.height,(name,crop,im.size)
        im=im.crop(crop)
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

p=doc.paragraphs[2];p.text='学号：2023141220023  姓名：易治行\n专业：计算机科学与技术  班级：102班  第9周';fmt(p)
fill(t.cell(0,1),['计算机网络']);fill(t.cell(0,3),[''])
fill(t.cell(1,1),['实验4 ICMP协议分析']);fill(t.cell(1,3),['2026年11月5日'])
fill(t.cell(2,1),['1. 捕获5次Ping回显请求与应答，分析ICMP字段、数据内容、校验范围及请求应答配对，计算实际往返时间。','2. 将ICMP数据增至2500字节，验证IPv4分片及重组；改变初始TTL，分析实际收到的Time Exceeded差错及所引原始报文。','3. 使用ICMP方式逐跳探测同一目标，对照命令输出与捕获报文，解释各跳响应、星号和到达目标的依据。'])
fill(t.cell(3,1),['硬件与系统：Apple M2 Mac，macOS 27.0.1；实际通信接口en0（Wi-Fi），MTU=1500。','抓包：Wireshark自带dumpcap 4.6.9；解析：TShark 4.6.9；图形分析：Wireshark 4.4.14。使用系统ping与traceroute -I，按指导书采用macOS等效参数。','本机IPv4为10.135.126.152；目标cs.scu.edu.cn解析为202.115.32.43。全部比较测试固定使用此IPv4地址，未更换目标。','正式记录：evidence/run-20261105-170801，四份原始pcapng及各次命令输出均保留。抓包过滤条件为ip proto 1，可同时捕获首片、后续分片和ICMP差错。'])
for row in t.rows:
 clean(row)
 for cell in row.cells:cell.vertical_alignment=WD_CELL_VERTICAL_ALIGNMENT.CENTER

_,c=page('实验内容\n（步骤和方法）','一 实验步骤与记录约定')
para(c,'先核对目标IPv4与实际出接口，再分别启动dumpcap捕获普通Ping、大包Ping、TTL测试和ICMP路径探测。各命令结束后继续捕获1秒再停止。以下为实际执行参数；每次Ping均发送5个请求。')
grid(c,['任务','macOS实际命令'],[['普通Ping','ping -n -c 5 -s 32 -W 1500 202.115.32.43'],['2500字节数据','ping -n -c 5 -s 2500 -W 1500 202.115.32.43'],['初始TTL','ping -n -c 5 -s 32 -m N -W 1000 202.115.32.43'],['ICMP路径探测','traceroute -I -n -m 30 -q 3 -w 1 202.115.32.43']],[1,3.55])
para(c,'Windows的-n 5、-l 2500、-i N分别对应本机-c 5、-s 2500、-m N。macOS的-n表示不解析名称，-W以毫秒指定等待时间；traceroute使用-I明确选择ICMP，不采用默认UDP方式。')
para(c,'TTL按2、1、3、4的顺序实测：先测2，未获超时差错后按要求补测1，再逐步增加到目标首次应答的4。路径探测每个TTL发送3次，最多30跳，本次在第4跳结束。')
grid(c,['简称','原始抓包文件','引用方式'],[['P','task1-ping.pcapng','P第3帧'],['L','task2-large.pcapng','L第1帧'],['T','task2-ttl.pcapng','T第13帧'],['R','task3-traceroute.pcapng','R第2帧']],[.45,2.3,1.8])
para(c,'以上文件均位于正式记录目录，帧号保持原始捕获编号，不因显示过滤器而改变。普通与路径探测显示icmp && ip.addr == 202.115.32.43；分片显示ip.proto == 1 && ip.addr == 202.115.32.43。不把抓到的其他背景ICMP事务计入实验。')
para(c,'命令输出截图由保存的标准输出日志在文本编辑器中直接打开，图下注明“输出记录”。抓包截图来自Wireshark实际解析界面；仅裁去无关区域与操作鼠标。')

_,c=page('数据记录\n和计算','二 任务1 普通Ping报文')
pic(c,'ping-command.png','普通Ping的完整命令输出记录',(0,60,900,355))
pic(c,'ping-list.png','P文件5组回显请求与应答及原始帧号',(0,135,1500,457))
qa(c,1,'本次Ping使用哪些ICMP报文 请求与应答的Type和Code是什么','本次5组请求均为Echo Request，Type=8、Code=0；5组应答均为Echo Reply，Type=0、Code=0。请求方向10.135.126.152 → 202.115.32.43，应答反向，见图1、图2。普通Ping没有收到本目标的Time Exceeded或Destination Unreachable。')
grid(c,['字段','首次请求 P第3帧','对应应答 P第4帧'],[['Type / Code','8 / 0','0 / 0'],['ICMP Checksum','0xc921','0xd121'],['Identifier BE','3611 / 0x0e1b','3611 / 0x0e1b'],['Sequence BE','0','0'],['IPv4 TTL','64','61'],['IPv4 Header Checksum','0xff8c','0x0665']],[1.65,1.45,1.45])

_,c=page('（接上）\n数据记录','二 任务1 数据字节与回显')
qa(c,2,'所选请求数据部分有多少字节 内容是什么 对应应答有何变化','P第3帧的ICMP数据共32字节，等于IPv4总长60−IPv4首部20−ICMP首部8。完整十六进制数据如下，图3与图4可对照两帧原始字节：')
mono(c,'6a ec 47 72 00 0c 89 67 08 09 0a 0b 0c 0d 0e 0f')
mono(c,'10 11 12 13 14 15 16 17 18 19 1a 1b 1c 1d 1e 1f')
para(c,'前8字节为本机ping写入的时间戳，Wireshark将其单独解析；剩余24字节为0x08至0x1f的递增值。它们大多不是可打印字符，ASCII区以点显示；个别字节可见j、G、r、g，不是Windows常见的字母填充字符串。图中的Data (24 bytes)仅为时间戳之外的子项，不能据此认定ICMP数据只有24字节。')
pic(c,'ping-request-data.png','P第3帧ICMP请求的数据与原始字节局部',(40,100,1158,555))
pic(c,'ping-reply-data-rtt.png','P第4帧应答的数据字节及Request frame和响应时间局部',(40,100,1158,555))
para(c,'P第4帧的32字节数据与请求逐字节一致；Identifier和Sequence也保持不变。Type由8改为0，因此ICMP校验和由0xc921变为0xd121；这不表示回显数据被修改。脚本核验5组请求与应答的数据均完全相同。')

_,c=page('（接上）\n数据记录','二 任务1 往返时间与校验范围')
qa(c,3,'首次收到应答的请求往返时间是多少 与Ping结果如何比较','首次收到应答的是P第3帧，捕获时间17:08:02.821656；对应P第4帧为17:08:02.825077。RTT=02.825077−02.821656=0.003421秒=3.421 ms。图2的相对时间同样满足0.358936−0.355515=0.003421秒；图4显示Response time为3.421 ms。')
para(c,'图1中icmp_seq=0的Ping显示3.521 ms，比抓包间隔多0.100 ms。两者取时位置不同，用户态发送/接收计时还会计入协议栈与调度等开销；报文内时间戳为17:08:02.821607，比出站捕获早49微秒。本次应报告实测差异，不能将命令显示值当作两帧捕获时间差。')
qa(c,4,'IPv4已有Header Checksum 为什么ICMP仍需Checksum 校验范围有何不同','IPv4 Header Checksum只覆盖该份IPv4首部，不覆盖其承载的ICMP首部和数据；路由转发改变TTL时还需更新IPv4首部校验和。ICMP Checksum从Type字段起覆盖整个ICMP报文，包含ICMP首部和数据；校验和计算时该字段先置零，按16位字反码求和再取反，奇数字节时补零参与计算。两层保护的字节范围不同，不能互相替代。')
pic(c,'ping-request-fields.png','P第3帧IPv4 Header Checksum与ICMP Checksum字段',(40,100,1158,870))
para(c,'图5请求IPv4首部校验和值为0xff8c，ICMP为0xc921；应答分别为0x0665与0xd121。截图中IPv4显示validation disabled，表示界面未启用该项验证，并非校验失败；离线启用TShark验证后，所选两帧IPv4与ICMP校验状态均为Good。')

_,c=page('（接上）\n数据记录','二 任务1 配对字段与任务2大包测试')
qa(c,5,'Identifier和Sequence Number有什么作用 本次如何对应变化','Identifier用于区分回显会话，Sequence Number用于区分同一会话中的请求。结合IP方向、标识符、序号及数据即可配对；应答回送请求的标识符与序号。本次普通Ping的Identifier BE固定为3611（0x0e1b），序号从0依次增至4，见图2及下表。不同ping进程的Identifier可以不同。')
grid(c,['请求帧','应答帧','Identifier BE','Sequence BE'],[[3,4,3611,0],[8,9,3611,1],[10,11,3611,2],[12,13,3611,3],[14,15,3611,4]],[.75,.75,1.65,1.4])
para(c,'Wireshark同时显示大端BE和小端LE解释。本文统一采用BE；例如序号字节00 01按BE为1，按LE为256，它们不是两次请求。')
pic(c,'large-command.png','2500字节ICMP数据的完整命令输出记录',(0,60,920,355))
qa(c,6,'发送2500字节ICMP数据是否发生IPv4分片 判断依据是什么','发生分片。图6显示5次均获2508字节ICMP应答（含8字节ICMP首部）。在L文件中，首个请求由第1、2帧组成，二者源/目的地址、Protocol=1及Identification=0x0dda相同；首片MF=1，第二片偏移非零且MF=0。实际字段和重组结果见图7、图8及下一页。')
pic(c,'large-list.png','L文件首个请求与应答各自的IPv4分片',(0,135,1500,325))

_,c=page('（接上）\n数据记录','三 任务2 分片字段与重组验证')
para(c,'第6题计算如下。下表“总长”均指每一片的IPv4 Total Length，包含该片20字节IPv4首部；“负载”指该片的IPv4负载。Fragment Offset原始字段以8字节为单位，另列换算后的字节偏移。')
grid(c,['帧号','IP ID','总长','负载','MF','偏移字段','字节偏移'],[[1,'0x0dda',1500,1480,1,0,0],[2,'0x0dda',1048,1028,0,185,1480],[3,'0x0405',1436,1416,1,0,0],[4,'0x0405',1112,1092,0,177,1416]],[.5,.85,.55,.55,.5,.8,.8])
para(c,'请求：第一片负载1500−20=1480字节；第二片1048−20=1028字节，185×8=1480，故覆盖范围0—1479和1480—2507，连续且不重叠。重组IPv4负载1480+1028=2508字节，减ICMP首部8后为2500字节数据；原始IPv4数据报总长应为20+2508=2528字节。')
pic(c,'large-reassembly.png','L第2帧的分片关联与2508字节IPv4负载重组结果',(40,95,1158,885))
para(c,'应答第3、4帧同理：1416+1092=2508字节，177×8=1416，ICMP数据仍为2500字节。应答分片边界与请求不同是实测现象，不应照抄请求的1480字节边界。这里只能从捕获确认其分片尺寸，不能仅据此断言链路MTU的具体配置。5次请求均验证了两片重组长度2508、ICMP数据长度2500。')

_,c=page('（接上）\n数据记录','三 任务2 小TTL反馈')
qa(c,7,'TTL设为2时收到什么响应 补测TTL为1的结果如何','T第1—5帧是初始TTL=2的5个请求，未捕获到与其对应的应答或差错；命令显示5发0收。随后按要求补测TTL=1，T第6、8、11、12、15帧发出5个请求；第13、16帧收到10.134.191.254返回的Time Exceeded，Type=11、Code=0，说明所引请求在转发过程中TTL耗尽。图9为两次命令输出记录。')
pic(c,'ttl-low-command.png','TTL=2与补测TTL=1的命令输出记录',(0,60,1000,755))
_,c=page('（接上）\n数据记录','三 任务2 TTL超时差错与原始请求')
pic(c,'ttl-error.png','T第13帧的超时差错及所引原IPv4首部',(40,95,1158,705))
para(c,'T第13帧对应第12帧请求：原IPv4 ID=0x13d3，源/目的10.135.126.152 → 202.115.32.43，Identifier=3356，Sequence=3均相符，见图10；差错外层IPv4源地址为10.134.191.254。差错中引用原IPv4首部和原ICMP首部，便于定位引发差错的请求。')
para(c,'TTL=1的命令统计仍为0次回显应答，因为Type 11差错不算目标的Echo Reply；这并不表示完全没有收到ICMP。TTL=2未返回差错也不能推出第二跳之后不可达，后续TTL=4已收到目标应答。')

_,c=page('（接上）\n数据记录','三 任务2 增大TTL后的应答')
pic(c,'ttl-high-command.png','TTL=3与TTL=4的完整命令输出记录',(0,60,1000,1110))
qa(c,8,'首次收到目标回显应答时设置的初始TTL是多少 能否作为固定值','本次首次为TTL=4，T第27帧发出该组第一个请求，第28帧收到202.115.32.43的Type=0、Code=0应答；该组5发5收。TTL=3时，5个请求分别收到202.115.39.102的Type=11、Code=0差错；TTL=2未见反馈，TTL=1补测收到2个差错。')
para(c,'这个4是本次源主机、目标与当时路径下的实测初始TTL；网络接入、路由选择、隧道及过滤策略变化都可能改变结果。应答到达本机时TTL=61是另一个方向的剩余TTL，不能把它当作本次设置的初始TTL，也不能用4作为其他目标或其他时刻的固定值。')

_,c=page('（接上）\n数据记录','四 历史攻击与ICMP路径探测')
qa(c,9,'历史上有哪些利用ICMP或Ping的网络攻击 举两类并说明区别','Smurf利用伪造受害者源地址的ICMP回显请求发往定向广播地址，使多台主机的应答集中返回受害者，形成反射和放大，消耗带宽。Ping of Death则利用畸形超长报文或分片重组触发旧协议栈的边界处理缺陷，可能造成崩溃或拒绝服务。')
para(c,'本实验采用真实源地址，向指定单播目标有限次、低速发送合法请求；2500字节数据在IPv4长度范围内正常分片与重组，没有伪造源地址、广播放大或构造越界报文。参考RFC 2644及CVE-1999-0128：')
para(c,'https://www.rfc-editor.org/rfc/rfc2644.html',size=8)
para(c,'https://www.cve.org/CVERecord?id=CVE-1999-0128',size=8)
pic(c,'traceroute-command.png','ICMP路径探测的完整命令输出记录',(0,60,1100,230))
qa(c,10,'Tracert与普通Ping的Type Code和数据部分有何异同','本机使用traceroute -I等效于指导书的ICMP Tracert，发送的都是Echo Request，Type=8、Code=0；目标返回Echo Reply，Type=0、Code=0。两者请求类型相同，但TTL策略与本次数据内容不同。普通Ping初始TTL=64、数据32字节（含8字节时间戳）；路径探测初始TTL逐步从1到4、每跳3次，其IPv4总长48、首部20、ICMP首部8，故数据20字节，本次均为00。')
pic(c,'traceroute-request.png','R第1帧ICMP路径探测请求与20字节零填充数据',(40,95,1158,585))
para(c,'图13的No response seen指未关联到该请求的Echo Reply；R第2帧实际返回的是Time Exceeded。是否收到差错仍须展开内嵌首部配对，不能仅依赖这一提示。')

_,c=page('（接上）\n数据记录','四 任务3 探测分组与实际响应')
qa(c,11,'共使用多少个不同初始TTL 各TTL对应多少请求 TTL如何变化','共4个初始TTL，即1、2、3、4，每个均3次，共12个请求。Identifier BE固定为40181（0x9cf5），Sequence BE从1至12连续增加。每发3次后TTL增加1；第4组收到目标回显应答后停止，无需继续到30。')
grid(c,['初始TTL','请求帧号 R','Sequence BE','响应帧号 R'],[[1,'1、3、4','1—3','2；另两次无'],[2,'5、6、7','4—6','均无'],[3,'8、10、12','7—9','9、11、13'],[4,'14、16、18','10—12','15、17、19']],[.65,1.5,1,1.4])
pic(c,'traceroute-list.png','R文件完整12个请求与7个响应',(0,135,1500,675))
qa(c,12,'收到了哪些源IP的响应 按Type Code分类并说明原因','共7个响应：10.134.191.254返回1个Type=11、Code=0，对应TTL=1；202.115.39.102返回3个Type=11、Code=0，对应TTL=3，原因均为转发时TTL耗尽。目标202.115.32.43返回3个Type=0、Code=0，对应TTL=4，表示已收到回显请求并作应答。本次没有收到本探测的Type=3不可达差错。')
qa(c,13,'第一个Time Exceeded由谁发送 对应输出中的哪一跳','R第2帧由10.134.191.254发往本机10.135.126.152，Type=11、Code=0，时间17:08:39.143440；它引用R第1帧的TTL=1请求，对应图12输出第1跳的第1次探测。')

_,c=page('（接上）\n数据记录','四 任务3 差错配对与内外层IPv4')
qa(c,14,'所选Time Exceeded对应哪个请求 配对依据是什么','选择R第2帧，匹配R第1帧。差错所引原IPv4源10.135.126.152、目的202.115.32.43、Protocol=1、Identification=0x9cf6，与第1帧一致；原ICMP Type=8、Code=0、Identifier=0x9cf5、Sequence=1也相同。外层地址反映差错发送者，不能用它替代内嵌原请求的目的地址。')
pic(c,'traceroute-error-outer.png','R第2帧差错外层IPv4与Time Exceeded字段',(40,95,1158,675))
pic(c,'traceroute-error-inner.png','R第2帧所引原IPv4与原ICMP配对字段',(120,220,1158,790))
qa(c,15,'所选响应外层与内嵌原始IPv4的TTL分别是多少 各属于哪个报文','外层IPv4的TTL=64，属于路由器10.134.191.254发送、供本机接收的差错数据报；内嵌IPv4的TTL=1，属于引发差错的原探测请求。内嵌首部是路由器引用的报文副本；实际捕获显示1，不能机械写成0，也不能把外层64误认为请求初始TTL。两层属于不同方向、不同数据报。')

_,c=page('（接上）\n数据记录','四 任务3 到达判断与星号')
qa(c,16,'Tracert如何判断已到达目标 本次是否到达 依据是什么','对于本实验采用的ICMP回显探测，收到目标IP发来的匹配Echo Reply即可认定该次探测到达目标；途中路由器的Type 11只说明TTL耗尽。此次已到达：R第15、17、19帧均由202.115.32.43返回Type=0、Code=0，Identifier=0x9cf5，Sequence=10、11、12，分别匹配第14、16、18帧TTL=4的请求。')
pic(c,'traceroute-destination.png','R第14—19帧目标回显应答与对应请求',(0,135,1500,370))
para(c,'图12的第4跳列出目标地址及6.841、8.301、8.433 ms，随后命令结束；抓包中目标应答与输出相互验证。这里使用ICMP -I，不能套用默认UDP traceroute以“端口不可达”作为到达依据的判定。')
qa(c,17,'Tracert输出的星号表示什么 能否判断后续网络均不可达','每个星号表示在本次设置的等待窗口1秒内，该探测没有收到工具可匹配的有效响应。可能与路由器不回ICMP、过滤、限速、拥塞丢失或响应晚到等有关；仅凭星号不能确定其中某个原因，更不能判定后续网络全部不可达。')
para(c,'本次第1跳第2、3次和第2跳3次均显示星号，R第3—7帧确有相应请求而未捕获对应响应。但第3跳3次均返回Time Exceeded，第4跳3次均返回目标Echo Reply，直接说明前面的星号未阻止后续探测到达。')
para(c,'理论依据：RFC 792规定Echo与Time Exceeded字段及差错引用内容；RFC 791规定IPv4首部、TTL与分片。本文数值取自本次原始抓包，不以规范示例替代实测。')
para(c,'https://www.rfc-editor.org/rfc/rfc792.html',size=8)
para(c,'https://www.rfc-editor.org/rfc/rfc791.html',size=8)

tt,c=page('结 论\n（结 果）','实验结果')
para(c,'1. 普通Ping的5个请求和5个应答逐一配对，Type/Code分别为8/0和0/0，Identifier=3611，Sequence=0—4。32字节数据均逐字节原样回显；首次抓包RTT=3.421 ms，命令计时3.521 ms。')
para(c,'2. 2500字节ICMP数据在出站捕获中分为IPv4总长1500和1048的两片。偏移字段185对应1480字节，重组IPv4负载2508字节，扣除8字节ICMP首部后为2500。应答分片边界不同，但重组长度相同。')
para(c,'3. TTL=2未见反馈；TTL=1补测收到2个Time Exceeded，TTL=3收到5个Time Exceeded，TTL=4首次收到目标回显应答。Ping的“0次回显应答”统计不能用来否认已收到的差错报文。')
para(c,'4. ICMP路径探测使用TTL=1—4，每组3次。首个差错由10.134.191.254发出，其外层IPv4 TTL=64，内嵌原IPv4 TTL=1；第4跳目标回显应答证明到达。第2跳星号与后续目标可达同时存在。')
def appendrow(index,label):
 el=deepcopy(template.tr_lst[index]);tt._tbl.append(el);row=tt.rows[-1];clean(row)
 for cell in [row.cells[0],row.cells[1]]:clear(cell)
 para(row.cells[0],label);row.cells[0].vertical_alignment=WD_CELL_VERTICAL_ALIGNMENT.CENTER
 for p in row.cells[0].paragraphs:fmt(p,align=WD_ALIGN_PARAGRAPH.CENTER)
 return row.cells[1]
c=appendrow(8,'小 结')
para(c,'本次实验中，分片、回显和差错需要使用不同的分析视角。分片不能只用icmp过滤，以免漏掉未独立解析ICMP的片段；数据长度应从分层长度关系核对。读取差错时须先分清外层报文和所引原始报文，再用IP ID、Identifier及Sequence进行配对。')
para(c,'命令统计与抓包回答的问题也有区别：Ping主要统计目标回显应答，路径探测的星号只说明该次未及时收到反馈。应把实际报文字段、时间与命令输出相互核验，再解释网络现象。')
c=appendrow(9,'指导老师\n评 议');para(c,'\n\n成绩评定：                 指导教师签名：')
doc.core_properties.author='易治行';doc.core_properties.title='实验4 ICMP协议分析 实验报告'
out=E/'03_实验4_易治行_2023141220023.docx';doc.save(out)
editable={'word/document.xml','word/_rels/document.xml.rels','[Content_Types].xml','docProps/core.xml'}
with zipfile.ZipFile(ref) as src,zipfile.ZipFile(out) as made:
 parts={n:made.read(n) for n in made.namelist()}
 for n in src.namelist():
  if n not in editable:parts[n]=src.read(n)
with zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED) as fixed:
 for n,data in parts.items():fixed.writestr(n,data)
assert hashlib.sha256((R/'experiments/实验报告模板.doc').read_bytes()).hexdigest()==hsh
print(json.dumps({'docx':str(out),'figures':fig},ensure_ascii=False))
