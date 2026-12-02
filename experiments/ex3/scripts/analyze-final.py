from pathlib import Path
import subprocess, json, hashlib, sys

E = Path(__file__).resolve().parents[1]
W = Path('/Applications/Wireshark.app/Contents/MacOS')
T = E / 'evidence/final'
T.mkdir(exist_ok=True)

def run(tool, *args):
    return subprocess.check_output([str(W/tool), *map(str,args)])

source = Path((E/'evidence/current-browser-capture.txt').read_text().strip())
posts = run('tshark','-r',source,'-Y','http.request.method == POST','-T','fields','-e','tcp.stream','-e','http.user_agent').decode().splitlines()
streams = [line.split('\t')[0] for line in posts if 'Chrome/' in line]
assert streams, 'No real Chromium POST found'
stream = streams[-1]
run('tshark','-r',source,'-Y',f'tcp.stream == {stream}','-w',T/'tcp-upload.pcapng')
run('tshark','-r',E/'evidence/ex3-20261029-124658.pcapng','-Y','frame.number == 59 || frame.number == 60','-w',T/'udp.pcapng')
final = T/'ex3-analysis.pcapng'
run('mergecap','-w',final,T/'udp.pcapng',T/'tcp-upload.pcapng')
fields = ['frame.number','frame.time_epoch','frame.time_relative','ip.src','ip.dst','ip.len','ip.hdr_len','ip.proto','udp.srcport','udp.dstport','udp.length','udp.checksum','tcp.stream','tcp.srcport','tcp.dstport','tcp.seq','tcp.ack','tcp.len','tcp.flags','tcp.hdr_len','tcp.window_size_value','tcp.options.mss_val','tcp.options.wscale.shift','tcp.options','tcp.analysis.acks_frame','tcp.analysis.ack_rtt','tcp.payload','http.request.method','http.response.code']
args=['-r',final,'-T','fields','-E','separator=\t','-E','occurrence=f']
for f in fields:args += ['-e',f]
rows=[dict(zip(fields,line.split('\t'))) for line in run('tshark',*args).decode().splitlines()]
tcp=[r for r in rows if r.get('tcp.stream')]
client=tcp[0]['ip.src']; server=tcp[0]['ip.dst']
flags=lambda r:int(r['tcp.flags'],16)
fins=[r for r in tcp if flags(r)&1]
assert len({r['ip.src'] for r in fins})==2, 'Both FIN directions are required'
assert not any(flags(r)&4 for r in tcp), 'RST present: do not call this a normal close'
for fin in fins:
    assert any(r['ip.src'] == fin['ip.dst'] and int(r['frame.number']) > int(fin['frame.number']) and int(r['tcp.ack'])==int(fin['tcp.seq'])+1 and flags(r)&16 for r in tcp), 'A FIN is not acknowledged'
data=[r for r in tcp if r['ip.src']==client and int(r['tcp.len'])>0]
buf=bytearray(max(int(r['tcp.seq'])+int(r['tcp.len']) for r in data)-1)
for r in data:
    offset=int(r['tcp.seq'])-1
    buf[offset:offset+int(r['tcp.len'])]=bytes.fromhex(r['tcp.payload'].replace(':',''))
alice=(E/'files/alice.txt').read_bytes()
assert alice in buf, 'The uploaded file differs from alice.txt'
(T/'client-upload.bin').write_bytes(buf)
(T/'follow-stream.txt').write_bytes(run('tshark','-r',final,'-q','-z','follow,tcp,ascii,0'))
(T/'decoded-packets.txt').write_bytes(run('tshark','-r',final,'-V','-x'))
(T/'packets.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2))
handshake=[r for r in tcp if flags(r)&2][:2]
third=next(r for r in tcp if int(r['frame.number'])>int(handshake[1]['frame.number']) and r['ip.src']==client and not flags(r)&2)
ack=next(r for r in tcp if r['ip.src']==server and r.get('tcp.analysis.ack_rtt') and int(r['tcp.analysis.acks_frame'] or 0) in {int(d['frame.number']) for d in data})
acked=next(r for r in data if r['frame.number']==ack['tcp.analysis.acks_frame'])
close_start=int(fins[0]['frame.number'])
summary={'source_capture':str(source),'original_stream':stream,'analysis_capture':str(final),'packet_count':len(rows),'client':client,'server':server,'client_port':tcp[0]['tcp.srcport'],'handshake':handshake+[third],'first_data':data[:3],'ack':ack,'acked_data':acked,'close':[r for r in tcp if int(r['frame.number'])>=close_start],'alice_bytes':len(alice),'alice_sha256':hashlib.sha256(alice).hexdigest(),'upload_tcp_bytes':len(buf),'capture_sha256':hashlib.sha256(final.read_bytes()).hexdigest()}
(T/'summary.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2))
print(json.dumps({k:v for k,v in summary.items() if k not in ['handshake','first_data','ack','acked_data','close']},ensure_ascii=False,indent=2))
