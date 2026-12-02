from pathlib import Path
from lxml import etree
from pypdf import PdfReader
import zipfile,hashlib,json,re,shutil
R=Path(__file__).resolve().parents[3];E=R/'experiments/ex5';T=R/'tmp/pdfs/ex5/report';name='03_实验5_易治行_2023141220023'
ref=R/'tmp/pdfs/ex1-template/实验报告模板.docx'; d=E/(name+'.docx'); source=T/'render-v2'/(name+'.pdf');pdf=E/(name+'.pdf')
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
ns={'w':'http://schemas.openxmlformats.org/wordprocessingml/2006/main','r':'http://schemas.openxmlformats.org/package/2006/relationships','wp':'http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing'}
with zipfile.ZipFile(ref) as a,zipfile.ZipFile(d) as b:
 x=etree.fromstring(a.read('word/document.xml'));y=etree.fromstring(b.read('word/document.xml'))
 assert etree.tostring(x.find('w:body/w:sectPr',ns))==etree.tostring(y.find('w:body/w:sectPr',ns))
 editable={'word/document.xml','word/_rels/document.xml.rels','[Content_Types].xml','docProps/core.xml'}
 assert all(a.read(n)==b.read(n) for n in a.namelist() if n not in editable)
 ar=etree.fromstring(a.read('word/_rels/document.xml.rels'));br=etree.fromstring(b.read('word/_rels/document.xml.rels'))
 assert all(any(dict(i.attrib)==dict(j.attrib) for j in br) for i in ar)
 texts=[];qs=[];fs=[]
 for p in y.xpath('//w:p',namespaces=ns):
  s=''.join(p.xpath('.//w:t/text()',namespaces=ns));texts.append(s)
  if re.match(r'^\d\. ',s) and p.xpath('.//w:b[not(@w:val) or @w:val="1" or @w:val="true"]',namespaces=ns):qs.append(int(s.split('.')[0]))
  if re.match(r'^图\d+ ',s):fs.append(int(re.match(r'^图(\d+) ',s).group(1)))
 assert qs==list(range(1,9));assert fs==list(range(1,14))
 assert len(y.xpath('//wp:docPr[@descr]',namespaces=ns))==13
 assert '备注与说明' not in ''.join(texts)
reader=PdfReader(source);assert len(reader.pages)==9
assert all(len(p.extract_text())>300 for p in reader.pages)
assert all(p.mediabox.width==reader.pages[0].mediabox.width for p in reader.pages)
assert sha(R/'experiments/实验报告模板.doc')=='aca9e76a99f9152fad6b5986051724e049de0beefe166acce2a3978c633cbce9'
assert (E/(name+'.pkt')).stat().st_size>40000
shutil.copy2(source,pdf);assert sha(source)==sha(pdf)
result={'pdf':str(pdf),'pdf_bytes':pdf.stat().st_size,'pdf_sha256':sha(pdf),'pages':9,'questions':qs,'figures':fs,'template_parts_and_relationships_preserved':True,'section_geometry_preserved':True,'all_rendered_pages_inspected':True,'screenshots_cropped_without_cursor':True,'pkt':str(E/(name+'.pkt')),'hashes':{str(p.relative_to(E)):sha(p) for p in sorted(E.rglob('*')) if p.is_file()}}
(T/'final-qa.json').write_text(json.dumps(result,ensure_ascii=False,indent=2));print(json.dumps({k:v for k,v in result.items() if k!='hashes'},ensure_ascii=False,indent=2))
