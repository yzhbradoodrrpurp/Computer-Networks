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
E=R/'experiments/ex6'; T=R/'tmp/pdfs/ex6/report'; T.mkdir(parents=True,exist_ok=True)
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


from ipaddress import ip_network, ip_address
B='数据记录\n和计算'
C='（接上）\n数据记录'
def sec(title,label=C):
    return page(label,title)[1]
def score_page(i,n,end):
    c=sec(f'题{i} 配置检查')
    para(c,f'在活动窗口确认 Completion 为 100%，再进入 Check Results 的 Assessment Items。界面列出的 {n} 项均为 Correct。')
    pic(c,f'{i}-completion.png',f'题{i} 活动完成度 100%', (0,1473,290,1515) if i==1 else (1000,1473,1300,1515),width=2.5)
    pic(c,f'{i}-items.png',f'题{i} 全部 {n} 项评分明细',(42,346,843,end),width=4.15)
def ip_pic(c,n,title):
    pic(c,n+'.png',title,(40,129,910,557),width=3.75)
def cli(c,n,title,y1,y2,x=900,width=4.65):
    pic(c,n+'.png',title,(47,y1,x,y2),width=width)

p=doc.paragraphs[2]
p.text='学号：2023141220023  姓名：易治行\n专业：计算机科学与技术  班级：102班  第11周'
fmt(p)
fill(t.cell(0,1),['计算机网络'])
fill(t.cell(0,3),[''])
fill(t.cell(1,1),['实验6 IPv4子网划分与编址'])
fill(t.cell(1,3),['2026年11月18日'])
fill(t.cell(2,1),['验证 IPv4 地址、子网掩码和默认网关对本地及远端可达性的影响。按主机数和串口链路需求划分 VLSM 子网，计算网络地址、广播地址和可用范围，完成指定接口的编址。'])
fill(t.cell(3,1),['使用 macOS 上的 Cisco Packet Tracer 9.0.1 与配套四份学生版活动。连通性结果取自 PC Command Prompt。路由器的地址、掩码和接口状态取自 IOS CLI。四题均用各自活动的 Check Results 和 Assessment Items 核验。'])
for row in t.rows:
    clean(row)
    for cell in row.cells: cell.vertical_alignment=WD_CELL_VERTICAL_ALIGNMENT.CENTER

c=sec('题1 三台主机的 IPv4 配置','实验内容\n（步骤和方法）')
para(c,'保持原有拓扑和 RIP 配置，只在三台 PC 的 FastEthernet0 输入静态 IPv4 地址、掩码和默认网关。完成对照测试后恢复 LAXpc 的正确网关。')
grid(c,['主机','IPv4地址','掩码','默认网关'],[[a,f'192.168.{i}.2','255.255.255.0',f'192.168.{i}.1'] for i,a in enumerate(['LAXpc','PHXpc','ATLpc'],1)],[.8,1.2,1.3,1.25])
for pc in ['lax','phx','atl']: ip_pic(c,f'1-{pc}-ip',f'{pc.upper()}pc 的最终 IPv4 配置')
score_page(1,9,923)

c=sec('题1 LAXpc 的网关对照',B)
grid(c,['网关','本地 192.168.1.1','远端 192.168.2.2'],[['未配置','4发4收','4发0收'],['192.168.1.1','4发4收','4发3收'],['192.168.1.254','4发4收','4发0收'],['192.168.2.1（补测）','—','4发4收'],['恢复 192.168.1.1','—','4发4收']],[1.6,1.45,1.5])
for a,b in [('true-empty','初始未配置网关（0.0.0.0）'),('lax-ip','正确网关 192.168.1.1'),('gw-unused','同网段不存在的网关 192.168.1.254'),('gw-cross','跨网段网关 192.168.2.1')]:
    pic(c,f'1-{a}.png',b,(50,487,890,555),width=4.1)
para(c,'两个目标均为固定 IPv4 地址。本地比较使用 LAX 路由器接口，远端比较使用 PHXpc。每次 Ping 发送四个请求。')
for suffix,title,y1,y2 in [
    ('group-empty','未配置默认网关',220,785),
    ('group-good','配置正确的默认网关',680,1288),
    ('group-unused','配置同网段不存在的网关',742,1288),
]:
    c=sec('题1 '+title)
    cli(c,'1-final-'+suffix,title+'时的两次完整 Ping',y1,y2,745)
    if suffix=='group-good':
        para(c,'首次 Ping 远端有 1 次超时，后续收到 3 次应答。恢复网关后的复测收到全部 4 次应答。首轮丢包可能与邻居解析或转发表准备有关，本实验没有单独捕获 ARP 来确认。')
c=sec('题1 跨网段网关与恢复复测')
cli(c,'1-final-cross','填入跨网段网关后的远端 Ping',961,1288,745)
cli(c,'1-final-restore','恢复正确网关后的远端 Ping',961,1288,745)
qa(c,1,'不同网关下本地与远端目标有何差异','三组本地 Ping 均为 4 发 4 收。192.168.1.2 与 192.168.1.1 按 /24 取网络号均为 192.168.1.0，LAXpc 直接解析本地目的的 MAC。远端 192.168.2.2 的网络号为 192.168.2.0，需要可达的下一跳。未配置网关或指定 192.168.1.254 时均 4 发 0 收。正确网关组首次 4 发 3 收。')
qa(c,2,'如何区分三种网关情况并验证恢复','用配置截图区分未配置时的 0.0.0.0、本子网无人使用的 192.168.1.254，以及按 /24 属于另一子网的 192.168.2.1。前两者的远端 Ping 都失败，但含义分别是没有配置下一跳和配置了无法解析的本地下一跳。输入跨网段地址后仿真仍收到 4 个应答。单凭回显无法确认实际采用的下一跳，因此保留该观察并以重设 192.168.1.1 后 Ping 同一远端目标的 4 发 4 收确认恢复。')

c=sec('题2 三台主机与本地网关')
para(c,'按活动地址表配置三台 PC 与三台路由器的 Fa0/0。每个 Fa0/0 下输入 ip address 与 no shutdown。原串口和路由配置保持不动。')
for i in range(1,4): ip_pic(c,f'2-pc{i}-ip',f'PC{i} 的实际 IPv4 配置')
c=sec('题2 三台路由器以太网接口')
for i in range(1,4): cli(c,f'2-r{i}',f'R{i} Fa0/0 的实际地址和接口状态',822,1183)
c=sec('题2 三台主机完整网关 Ping')
for i in range(1,4): cli(c,f'2-pc{i}-ping',f'PC{i} 到本地网关的完整 Ping',216,533,745,width=3.95)
score_page(2,18,1433)
c=sec('题2 子网计算与故障定位')
qa(c,3,'选一组主机和网关计算子网地址','PC1 为 172.16.3.10，R1 Fa0/0 为 172.16.3.1。两端掩码均是 255.255.255.0，即前 24 位为网络部分，后 8 位为主机部分。分别按掩码逐位与，172.16.3.10 AND 255.255.255.0 = 172.16.3.0，172.16.3.1 AND 255.255.255.0 = 172.16.3.0。R1 Fa0/0 实测 up/up，PC1 Ping 到网关 4 发 4 收，说明两者可经所在二层链路直接通信。另两组也各 4 发 4 收。')
qa(c,4,'如何区分端口未启用与主机配置错误','用 show ip interface brief 核对对应 Fa0/0 的 IP-Address、Status、Protocol。Status 为 administratively down 时先检查管理开关。Status 与 Protocol 均为 up 时，比对 PC 的 IPv4 Address、Subnet Mask、Default Gateway 及路由器接口的 IP 与掩码。检查网关是否为所连接的 Fa0/0、双方网络号是否一致，以及地址是否重复。再 Ping 本地网关复测。')

def vlsm_table(c,rows):
    data=[]
    for purpose,cidr,ports in rows:
        net=ip_network(cidr)
        data.append([purpose,f'{net}\n{net.netmask}',f'{net.broadcast_address}\n{net[1]} 至\n{net[-2]}','\n'.join(ports)])
    grid(c,['用途','网络前缀及掩码','广播及可用范围','接口及实际地址'],data,[.62,1.15,1.25,1.53])
def iface(r,i,addr): return f'{r} {i}\n{addr}'
def checked(rows,base):
    parent=ip_network(base)
    nets=[]
    for _,cidr,ports in rows:
        n=ip_network(cidr)
        assert n.subnet_of(parent) and all(not n.overlaps(p) for p in nets)
        for port in ports:
            addr=ip_address(port.splitlines()[-1])
            assert n[1]<=addr<=n[-2]
        nets.append(n)
    return sum(n.num_addresses for n in nets)
p3='192.168.1.'
rows3=[
 (p, p3+str(offset)+'/'+str(pre),[iface(r,port,p3+str(offset+1))])
 for p,offset,pre,r,port in [('LAN A',0,26,'Router4','Fa0/0'),('LAN B',64,26,'Router4','Fa0/1'),('LAN C',128,27,'Router3','Fa0/0'),('LAN D',160,27,'Router3','Fa0/1'),('LAN E',192,28,'Router5','Fa0/0'),('LAN F',208,28,'Router5','Fa0/1')]]
for j,(offset,r,i,s,k) in enumerate([(224,'Router4','S0/0/0','Router3','S0/0/0'),(228,'Router4','S0/0/1','Router5','S0/0/1'),(232,'Router3','S0/0/1','Router5','S0/0/0')],1):
    rows3.append((f'串口{j}',p3+str(offset)+'/30',[iface(r,i,p3+str(offset+1)),iface(s,k,p3+str(offset+2))]))
assert checked(rows3,'192.168.1.0/24')==236
c=sec('题3 VLSM 九个子网的划分')
para(c,'母块为 192.168.1.0/24。按活动顺序为 60、60、30、30、14、14 台主机依次分配 /26、/26、/27、/27、/28、/28，块长依次为 64、64、32、32、16、16。LAN 共占 224 个地址，随后从 .224 分配三个 /30，每块占 4 个地址。共占 236 个地址，余 20 个。')
vlsm_table(c,rows3)
for r,y in [(4,435),(3,415),(5,395)]:
    c=sec(f'题3 Router{r} 的四个接口')
    cli(c,f'3-router{r}',f'Router{r} 的四个地址、掩码与接口状态',y,1183)
    if r==4: qa(c,5,'60 台和 30 台所需的最小前缀为何不同','各子网可用数为 2^h − 2。LAN A 需 60 台，5 个主机位只提供 30 个地址，至少需 6 位，故为 /26，62 个可用。LAN C 需 30 台，5 位正好够用，故为 /27，30 个可用。块长分别是 64 和 32。')
    if r==5: qa(c,6,'用实际串口两端地址验证 /30','链路1 的 Router4 S0/0/0 为 192.168.1.225，Router3 S0/0/0 为 192.168.1.226。用 255.255.255.252 按位与，两者均得到 .224。四个地址为 .224 至 .227，.224 是网络地址，.227 是广播，只有 .225 和 .226 可用。链路2 与链路3 分别占 .228 至 .231、.232 至 .235，与链路1不重叠。该题验收范围为接口编址。')
score_page(3,24,1608)

p4='172.16.'
rows4=[
 (purpose,p4+net,[iface(r,i,p4+address)])
 for purpose,net,r,i,address in [
 ('LAN A','66.0/23','HQ','Fa0/0','66.1'),('LAN B','64.0/23','HQ','Fa0/1','64.1'),
 ('LAN C','69.0/24','East','Fa0/0','69.1'),('LAN D','68.0/24','East','Fa0/1','68.1'),
 ('LAN E','70.128/25','West','Fa0/0','70.129'),('LAN F','70.0/25','West','Fa0/1','70.1')]]
for j,(a,i,r,b) in enumerate([('71.0','S0/0/0','West',1),('71.4','S0/2/0','East',5),('71.8','S0/0/1','Router2',9)],1):
    rows4.append((f'串口{j}',p4+a+'/30',[iface('HQ',i,p4+f'71.{b}'),iface(r,'S0/0/0',p4+f'71.{b+1}')]))
assert checked(rows4,'172.16.64.0/21')==1804
c=sec('题4 较大地址块的九个子网')
para(c,'母块为 172.16.64.0/21。500、250、120 台主机分别需 /23、/24、/25，可用地址分别为 510、254、126。每档各两个 LAN。串口1至3随后分配三个 /30，每端各用一个可用地址。下表按 LAN 用途列出实际通过评分的接口与地址。')
vlsm_table(c,rows4)
c=sec('题4 HQ 五个接口及 DCE 时钟')
cli(c,'4-hq-swap','HQ 两个以太网接口的最终地址及掩码、五个已配置接口的状态',714,1168)
cli(c,'4-hq','HQ 三个串口的地址、掩码与时钟配置',597,946)
cli(c,'4-clock','HQ Serial0/2/0 控制器显示 DCE 时钟 64000',594,696)
cli(c,'4-clock-final','HQ Serial0/2/0 的最终状态为 up/up，IPv4 为 172.16.71.5/30',592,695)
c=sec('题4 West 和 East 的最终 LAN 编址')
for r in ['west','east']:
    cli(c,f'4-{r}-swap',f'{r.title()} 的最终 LAN 地址、掩码与接口状态',750,1168)
c=sec('题4 三个远端串口的地址与掩码')
for r in ['west','east','router2']:
    cli(c,f'4-{r}',f'{r.title()} 串口的配置命令与结果',832,1183)
score_page(4,20,1483)
c=sec('题4 地址边界与剩余空间')
qa(c,7,'第一个 /23 的边界如何对齐','按地址从低到高，第一个 /23 为 172.16.64.0/23，用于 LAN B。掩码 255.255.254.0，网络地址 172.16.64.0，广播 172.16.65.255，第三字节由 64 跨到 65。若从奇数第三字节 65 出发，掩码会清零第三字节的最低位，归回 64，可能与先前分配的块重叠。可用范围是 172.16.64.1 至 172.16.65.254。')
qa(c,8,'在当前分配下能否再划出 250 主机 LAN','/21 有 2^11 = 2048 个地址。现有分配占 2×512 + 2×256 + 2×128 + 3×4 = 1804 个，剩余 244 个，即 172.16.71.12 至 172.16.71.255。250 台至少需 /24，占 256 个地址，可用 254 个。剩余 244 小于 256，且最后一个 /24 的起始地址 172.16.71.0 已分配给串口，因此不能新增符合要求的 LAN。')
para(c,'排查评分时，首次按表顺序把各等长块依次分给 Fa0/0 和 Fa0/1，活动给出 70%，扣分为六项 LAN IP Address。掩码与已评分串口均正确。保留九个地址块与串口配置，在 HQ、East、West 各自的同规格 LAN 间对调地址块，使用各块的首个可用地址后达到 100%。')
tt,c=page('结 论\n（结 果）','实验结果')
para(c,'四个活动的完成度均达到 100%，评分明细全部通过。第一题验证了未配置网关和填入同网段不存在地址时，局域网内仍可达，但远端 Ping 全部超时。第二题三台 PC 各自到网关均为 4 发 4 收。第三、四题各划分 9 个互不重叠的子网并完成 12 个接口的编址。HQ Serial0/2/0 核实为 DCE 64000 bit/s，最终 up/up。')

def appendrow(index,label):
 el=deepcopy(template.tr_lst[index]);tt._tbl.append(el);row=tt.rows[-1];clean(row)
 for cell in [row.cells[0],row.cells[1]]:clear(cell)
 para(row.cells[0],label);row.cells[0].vertical_alignment=WD_CELL_VERTICAL_ALIGNMENT.CENTER
 for p in row.cells[0].paragraphs:fmt(p,align=WD_ALIGN_PARAGRAPH.CENTER)
 return row.cells[1]
c=appendrow(8,'小 结');para(c,'子网划分先确定能容纳主机数的最小前缀，再检查地址边界和互斥性。填写接口后同时核对掩码、端口对应与实测状态。')
c=appendrow(9,'指导老师\n评 议');para(c,'\n\n成绩评定：                 指导教师签名：')
doc.core_properties.author='易治行';doc.core_properties.title='实验6 IPv4子网划分与编址 实验报告'
out=T/'03_实验6_易治行_2023141220023.docx';doc.save(out)
editable={'word/document.xml','word/_rels/document.xml.rels','[Content_Types].xml','docProps/core.xml'}
with zipfile.ZipFile(ref) as src,zipfile.ZipFile(out) as made:
 parts={n:made.read(n) for n in made.namelist()}
 for n in src.namelist():
  if n not in editable:parts[n]=src.read(n)
with zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED) as fixed:
 for n,data in parts.items():fixed.writestr(n,data)
assert hashlib.sha256((R/'experiments/实验报告模板.doc').read_bytes()).hexdigest()==hsh
print(json.dumps({'docx':str(out),'figures':fig},ensure_ascii=False))
