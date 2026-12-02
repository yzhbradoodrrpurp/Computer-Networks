from pathlib import Path
import subprocess,json,hashlib,collections
E=Path(__file__).resolve().parents[1]
R=Path((E/'evidence/current-run.txt').read_text().strip())
W=Path('/Applications/Wireshark.app/Contents/MacOS')
O=E/'evidence/analysis'; O.mkdir(exist_ok=True)
fields=['frame.number','frame.time_epoch','frame.time','frame.time_relative','frame.len','ip.src','ip.dst','ip.id','ip.ttl','ip.len','ip.hdr_len','ip.flags.mf','ip.frag_offset','ip.checksum','ip.checksum.status','ip.reassembled.length','ip.reassembled.data','ip.fragment','icmp.type','icmp.code','icmp.checksum','icmp.checksum.status','icmp.ident','icmp.seq','icmp.data','icmp.resp_in','icmp.resp_to','icmp.resptime','data.data','data.len']
allrows={}
for name in ['task1-ping','task2-large','task2-ttl','task3-traceroute']:
 cap=R/(name+'.pcapng')
 args=[str(W/'tshark'),'-2','-r',str(cap),'-o','ip.check_checksum:TRUE','-Y','ip.addr == 202.115.32.43','-T','fields','-E','separator=\t','-E','occurrence=a']
 for f in fields: args+=['-e',f]
 output=subprocess.check_output(args).decode()
 rows=[dict(zip(fields,line.split('\t'))) for line in output.splitlines()]
 allrows[name]=rows
 (O/(name+'.json')).write_text(json.dumps(rows,indent=2,ensure_ascii=False))
 (O/(name+'-decoded.txt')).write_bytes(subprocess.check_output([str(W/'tshark'),'-2','-r',str(cap),'-o','ip.check_checksum:TRUE','-Y','ip.addr == 202.115.32.43','-V','-x']))
p=allrows['task1-ping'];req=[r for r in p if r['icmp.type']=='8'];rep=[r for r in p if r['icmp.type']=='0']
assert len(req)==len(rep)==5
for a,b in zip(req,rep):
 assert a['icmp.ident']==b['icmp.ident'] and a['icmp.seq']==b['icmp.seq']
 assert a['icmp.data']==b['icmp.data'] and len(bytes.fromhex(a['icmp.data']))==32
assert req[0]['frame.number']=='3' and rep[0]['frame.number']=='4'
rtt=(float(rep[0]['frame.time_epoch'])-float(req[0]['frame.time_epoch']))*1000
assert abs(rtt-3.421)<0.001
large=allrows['task2-large'];frags=[r for r in large if r['ip.src']=='10.135.126.152']; assert len(frags)==10
for a,b in zip(frags[::2],frags[1::2]):
 assert a['ip.id']==b['ip.id'] and a['ip.len']=='1500' and b['ip.len']=='1048'
 assert a['ip.frag_offset']=='0' and b['ip.frag_offset']=='185'
 assert b['ip.reassembled.length']=='2508'
 assert len(bytes.fromhex(b['icmp.data']))==2500
tr=allrows['task3-traceroute']; probes=[r for r in tr if r['icmp.type']=='8']; stats=collections.Counter(int(r['ip.ttl']) for r in probes)
assert dict(stats)=={1:3,2:3,3:3,4:3}
assert len({r['icmp.ident'] for r in probes})==1
assert [int(r['icmp.seq']) for r in probes]==list(range(1,13))
errors=[r for r in tr if r['icmp.type']=='11,8']
for err in errors:
 original=next(x for x in probes if x['icmp.ident']==err['icmp.ident'] and x['icmp.seq']==err['icmp.seq'])
 assert err['ip.id'].split(',')[1]==original['ip.id']
summary={'run':str(R),'ordinary':{'pairs':[[a['frame.number'],b['frame.number']] for a,b in zip(req,rep)],'first_rtt_ms':round(rtt,3),'data_hex':req[0]['icmp.data']},'large_request_fragments':frags[:2],'traceroute_probes_by_ttl':dict(stats),'traceroute_responses':[r for r in tr if r['icmp.type']!='8'],'capture_sha256':{p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in R.glob('*.pcapng')}}
(O/'summary.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2))
print(json.dumps({k:v for k,v in summary.items() if k not in ['large_request_fragments','traceroute_responses']},ensure_ascii=False,indent=2))
