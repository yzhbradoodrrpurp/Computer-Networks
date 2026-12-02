if(ipc.network().getDeviceCount()!==0)throw new Error('Use a blank project');
var ws=ipc.appWindow().getActiveWorkspace().getLogicalWorkspace();
var rn=ws.addDevice(0,'1841',450,180);
var sn=ws.addDevice(1,'2950-24',450,350);
var p0=ws.addDevice(8,'PC-PT',200,180);
var p1=ws.addDevice(8,'PC-PT',700,350);
ipc.network().getDevice(rn).setName('Router0');
ipc.network().getDevice(sn).setName('Switch1');
ipc.network().getDevice(p0).setName('PC0');
ipc.network().getDevice(p1).setName('PC1');
for(var i=0;i<ipc.network().getDeviceCount();i++){var d=ipc.network().getDeviceAt(i);dprint(d.getName()+': '+d.getModel()+' '+d.getPorts());}
