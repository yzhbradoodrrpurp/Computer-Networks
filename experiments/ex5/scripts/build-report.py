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
E=R/'experiments/ex5'; T=R/'tmp/pdfs/ex5/report'; T.mkdir(parents=True,exist_ok=True)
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

p=doc.paragraphs[2];p.text='学号：2023141220023  姓名：易治行\n专业：计算机科学与技术  班级：102班  第10周';fmt(p)
fill(t.cell(0,1),['计算机网络']);fill(t.cell(0,3),[''])
fill(t.cell(1,1),['实验5 路由器配置实验']);fill(t.cell(1,3),['2026年11月11日'])
fill(t.cell(2,1),['1. 按指导书搭建1841路由器、2950-24交换机及两台PC，通过PC0的Console终端辨认四种IOS命令模式。','2. 配置Fa0/0与PC1的IPv4地址，对照接口关闭、启用时的状态及Ping结果。','3. 配置本地账户与VTY，验证Telnet认证、用户权限和enable二次认证，并解释网络可达与管理权限的区别。'])
fill(t.cell(3,1),['系统与软件：macOS；Cisco Packet Tracer 9.0.1.0858（本机实际版本）。1841仿真IOS为12.4(15)T1，指导书所用8.2.1版本的拓扑与任务要求保持一致。','设备：Router0（1841）1台，Switch1（2950-24）1台，PC0与PC1（PC-PT）各1台。全部配置、Ping与Telnet测试在Packet Tracer内完成。','Console终端：9600 bit/s、8数据位、无校验、1停止位、无流控。登录口令456、特权口令123仅为本次仿真实验值。','本报告按任务顺序记录实际操作并回答全部8题。已保存配置工程及原始界面截图；正文截图裁去无关区域和操作鼠标，未修改命令回显。'])
for row in t.rows:
 clean(row)
 for cell in row.cells:cell.vertical_alignment=WD_CELL_VERTICAL_ALIGNMENT.CENTER

_,c=page('实验内容\n（步骤和方法）','一 实验拓扑与操作步骤')
pic(c,'00-topology.png','本人搭建的实验拓扑及最终链路状态',(300,550,1690,1170))
grid(c,['链路','端口连接','线缆'],[['配置链路','PC0 RS-232 → Router0 Console','Console线'],['以太网链路1','Router0 Fa0/0 → Switch1 Fa0/1','铜直通线'],['以太网链路2','Switch1 Fa0/2 → PC1 Fa0','铜直通线']],[.9,2.75,.9])
para(c,'如图1，PC0仅通过串行Console线配置路由器；PC1经交换机访问路由器的以太网接口。Switch1保持默认二层配置，不设置管理IPv4，也不添加其他网段或路由。')
grid(c,['设备与接口','IPv4地址','掩码','默认网关'],[['Router0 Fa0/0','192.168.1.1','255.255.255.0','不设置'],['PC1 Fa0','192.168.1.2','255.255.255.0','192.168.1.1'],['PC0 RS-232','无需设置','无需设置','无需设置']],[1.1,1.1,1.3,1.05])
para(c,'操作顺序：①用PC0 Terminal连接Console，依次进入四种模式再返回；②通过同一Console接口配置Fa0/0，先shutdown并测试Ping，再no shutdown并复测；③仍用PC0配置本地账户、enable secret与VTY，在PC1测试错误认证、正确认证、提权前后配置权限，最后退出远程会话。')
para(c,'Router0是拓扑中的显示名称；本次未修改IOS主机名，因此实际命令提示符为Router。以下所有提示符按实测记录，不能用显示名称替换。')

_,c=page('数据记录\n和计算','二 任务1 Console接入与命令模式')
pic(c,'01-terminal-settings-clean.png','PC0串口终端实际参数',(48,134,1350,650))
pic(c,'02-console-modes.png','同一Console会话的四种模式及返回命令',(50,1080,850,1290))
qa(c,1,'PC0的配置线和PC1的以太网链路各有什么用途 为什么PC0无需IPv4地址','图1中的PC0 RS-232—Router0 Console是带外串行管理通道，用于初始化设备及输入IOS命令，按图2设置串口参数即可工作，不承载本次IPv4通信，因此PC0无需IPv4地址。PC1的Fa0—Switch1—Router0 Fa0/0链路承载以太网帧和IPv4分组，用于Ping与Telnet，需要配置地址和掩码。')
qa(c,2,'列出四种模式的实际提示符 并说明查看和修改配置所在模式','图3依次显示用户EXEC Router>、特权EXEC Router#、全局配置Router(config)#、接口配置Router(config-if)#。本次在Router#执行show ip interface brief查看接口状态；在Router(config)#配置username和enable secret等设备参数；在Router(config-if)#为Fa0/0配置ip address以及shutdown/no shutdown。')
para(c,'本次切换为enable → configure terminal → interface fa0/0。exit由接口模式返回全局配置，end返回特权EXEC；disable由特权EXEC返回用户EXEC，图3末尾实际回到Router>。')

_,c=page('（接上）\n数据记录','三 任务2 IPv4配置与接口状态')
pic(c,'04-pc1-ip-clean.png','PC1的IPv4地址 掩码与默认网关',(44,130,1354,640))
para(c,'经PC0 Console执行configure terminal、interface fa0/0、ip address 192.168.1.1 255.255.255.0，随后明确执行shutdown，再用end返回特权EXEC查看状态。PC1按图4设置静态地址，测试过程中不更换地址和连线。')
pic(c,'03-interface-down.png','Fa0/0配置地址后仍为管理性关闭',(50,990,850,1290))
pic(c,'06-interface-up.png','no shutdown后Fa0/0地址不变且状态为up up',(50,925,900,1290))
para(c,'图5中Status为administratively down，Protocol为down。图6执行no shutdown后出现接口与线路协议变为up的系统消息，show ip interface brief确认192.168.1.1为up/up。Fa0/1和Vlan1未用于本实验，仍关闭。')

_,c=page('（接上）\n数据记录','三 任务2 Ping对照与子网计算')
pic(c,'05-ping-down.png','接口关闭时PC1 Ping四次全部超时',(50,225,850,515))
pic(c,'07-ping-up.png','接口启用后PC1 Ping四发四收',(50,485,850,785))
qa(c,3,'Fa0/0关闭与启用时接口 线路协议和Ping结果分别如何 为什么仅配置地址还不够','图5与图7：地址已为192.168.1.1，但接口administratively down、线路协议down，Ping发送4个、接收0个，丢失4个，丢包率100%。图6与图8：执行no shutdown且链路稳定后，Status和Protocol均up；Ping发送4个、接收4个、丢失0个，丢包率0%，4次应答均为bytes=32、time<1ms、TTL=255。')
para(c,'两次只改变接口管理状态，IPv4地址、掩码与接线保持不变；说明填写IP地址只完成三层参数设置，接口必须启用且链路正常，才能收发帧并完成通信。本次启用后的首轮Ping即4次成功，无需用重复测试替代首次结果。')
qa(c,4,'PC1与Fa0/0是否同一子网 Ping时需要转发到另一个网络吗','相同掩码255.255.255.0即/24。192.168.1.2 AND 255.255.255.0 = 192.168.1.0；192.168.1.1 AND 255.255.255.0 = 192.168.1.0，因此两者同属192.168.1.0/24。PC1通过ARP获得目的接口的MAC，交换机转发帧到Router0。目的192.168.1.1就是路由器本地接口，不需要路由器把请求转发到另一网络，由路由器自身处理并应答。图4的默认网关虽已设置，本次同子网通信不靠它进行跨网转发。')

_,c=page('（接上）\n数据记录','四 任务3 VTY配置与认证方式')
para(c,'保持Fa0/0启用，使用PC0 Console配置如下：username admin privilege 1 password 456；enable secret 123；line vty 0 4；login local；transport input telnet；exec-timeout 5 0；end。最后执行write memory，回显Building configuration...与[OK]，保存启动配置。')
pic(c,'08-vty-config.png','PC0 Console配置本地账户及VTY线路',(50,1048,900,1290))
pic(c,'14-running-vty.png','运行配置中的VTY 0至4及五分钟空闲超时',(50,950,650,1290),width=3.8)
qa(c,5,'本人VTY允许什么协议和认证方式 五分钟空闲超时限制什么时间','图9的transport input telnet允许Telnet接入；login local要求使用路由器本地用户名和口令认证，本次为admin与456。admin的权限为1，因此登录成功只进入用户EXEC。enable secret 123独立控制进入特权EXEC。图10再次核对了实际运行配置。')
para(c,'exec-timeout 5 0表示已建立的EXEC会话连续空闲5分钟0秒后自动结束，衡量会话没有输入或操作的持续时间；不是只给5分钟输入登录口令，也不是限制远程连接总共只能存在5分钟。本次核验配置值并主动退出会话，未把主动退出声称为实测空闲超时。')

_,c=page('（接上）\n数据记录','四 任务3 登录与两级权限实测')
pic(c,'09-telnet-invalid.png','Telnet已连接但错误登录口令被拒绝',(50,760,850,1030))
pic(c,'12-telnet-privileged.png','正确登录后提权前后执行配置命令的差异',(50,965,850,1190))
qa(c,6,'错误和正确口令分别得到什么结果 如何区分连接建立与认证通过','图11先显示Trying 192.168.1.1 ...Open，随后User Access Verification和Username，表明Telnet底层连接已建立，尚未通过用户认证。本次输入admin与错误口令000，回显% Login invalid并再次提示Username，会话未断开。在同一会话改用admin与456后出现Router>，这才证明用户已通过认证，见图12。密码输入不回显，判定依据是实际返回消息和提示符。')
qa(c,7,'enable前后进入全局配置的结果如何 两类口令分别控制什么','图12中，正确登录后在Router>执行configure terminal，出现^和% Invalid input detected，不能进入全局配置。随后执行enable，终端再次要求Password；输入独立特权口令123后到达Router#，再执行configure terminal成功，显示配置说明并进入Router(config)#。登录口令456控制VTY身份认证；特权口令123控制由用户EXEC提升到特权EXEC，登录成功不等于获得配置权限。')

_,c=page('（接上）\n数据记录','五 故障判断与验证结束')
qa(c,8,'PC1能Ping通Router0却不能Telnet登录 应优先检查哪两项 如何验证','先检查VTY允许的接入协议，进入Console的特权EXEC执行show running-config，翻到line vty 0 4段，确认存在transport input telnet，避免只允许其他协议或拒绝输入。其次检查认证方式与本地账户：确认同一VTY段有login local，且运行配置有username admin password 0 456（默认权限1）；核对输入用户名和口令。本次图9为设置命令，图10为运行配置，图11至图12为认证结果验证。Ping通只说明本次ICMP可达，不足以证明VTY服务和凭据配置正确。')
para(c,'本次运行配置中username行未重复显示privilege 1，是默认权限1的规范化输出；实际Telnet登录得到Router>，与用户EXEC权限相符。不能据此把账户改为privilege 15，否则会破坏登录与提权分离的验证。')
para(c,'实际异常与处理',True)
grid(c,['现象','定位依据与处理','复测结果'],[['初次脚本Console线未建立','端口查询返回名称为RS 232；改用实际端口名连接，保持其余链路不变','成功建立Console线，PC0 Terminal显示真实IOS启动及命令回显'],['核验命令被拒绝','界面输入未保留过滤符号，show running-config后附过滤词被IOS拒绝；改用不带过滤的show running-config并空格翻页','运行配置确有本地账户、Fa0/0地址及VTY配置；见图10'],['用户模式配置命令被拒绝','Router>下configure terminal返回Invalid input；这是权限验证的预期结果','enable二次认证后在Router#执行成功，见图12']],[1,2.1,1.45])
para(c,'验证结束后在Router(config)#执行end回到Router#，再执行exit退出远程会话；PC1显示Connection to 192.168.1.1 closed by foreign host并返回C:\\>。接口维持up/up，工程已保存。')
pic(c,'15-telnet-exit.png','结束Telnet会话后返回PC1命令提示符',(50,1200,850,1290))

tt,c=page('结 论\n（结 果）','实验结果')
para(c,'1. 按指定型号和端口完成一台1841、一台2950-24及两台PC的拓扑。PC0以9600、8、None、1、None参数通过RS-232—Console接入，不配置IPv4；同一会话验证了用户EXEC、特权EXEC、全局配置、接口配置及返回命令。')
para(c,'2. Router0 Fa0/0为192.168.1.1/24，PC1为192.168.1.2/24。地址与连线不变时，shutdown得到administratively down/down和100%丢包；no shutdown后得到up/up和0%丢包。IP地址正确还必须配合接口启用及链路正常。')
para(c,'3. VTY 0—4允许Telnet，采用本地账户认证并设置五分钟会话空闲超时。错误口令产生Login invalid；正确口令登录仅到Router>，配置命令被拒绝。enable再次认证后进入Router#并成功进入全局配置，验证了身份认证与配置权限的分别控制。')
para(c,'4. 最终已保存路由器启动配置和Packet Tracer工程，退出远程会话，Fa0/0保持启用。报告全部结果来自本次仿真，未将实验密码用于实际网络。')
def appendrow(index,label):
 el=deepcopy(template.tr_lst[index]);tt._tbl.append(el);row=tt.rows[-1];clean(row)
 for cell in [row.cells[0],row.cells[1]]:clear(cell)
 para(row.cells[0],label);row.cells[0].vertical_alignment=WD_CELL_VERTICAL_ALIGNMENT.CENTER
 for p in row.cells[0].paragraphs:fmt(p,align=WD_ALIGN_PARAGRAPH.CENTER)
 return row.cells[1]
c=appendrow(8,'小 结')
para(c,'本次实验把管理通道、数据通信和操作权限分开验证。Console适合无网络配置时初始化设备；以太网连通性需要同时检查地址、接口和链路；Telnet建立连接后还要完成本地账户认证，进入配置模式又需要独立提权。排查问题时，提示符和实际回显比单看连线或填写的IP地址更有依据。')
para(c,'在状态对照中保持地址与接线一致，只改变Fa0/0的管理状态，可以直接比较shutdown与no shutdown的效果。记录中保留认证失败和低权限拒绝结果，避免仅截图最终成功状态而遗漏验证过程。')
c=appendrow(9,'指导老师\n评 议');para(c,'\n\n成绩评定：                 指导教师签名：')
doc.core_properties.author='易治行';doc.core_properties.title='实验5 路由器配置实验 实验报告'
out=E/'03_实验5_易治行_2023141220023.docx';doc.save(out)
editable={'word/document.xml','word/_rels/document.xml.rels','[Content_Types].xml','docProps/core.xml'}
with zipfile.ZipFile(ref) as src,zipfile.ZipFile(out) as made:
 parts={n:made.read(n) for n in made.namelist()}
 for n in src.namelist():
  if n not in editable:parts[n]=src.read(n)
with zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED) as fixed:
 for n,data in parts.items():fixed.writestr(n,data)
assert hashlib.sha256((R/'experiments/实验报告模板.doc').read_bytes()).hexdigest()==hsh
print(json.dumps({'docx':str(out),'figures':fig},ensure_ascii=False))
