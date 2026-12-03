#!/usr/bin/env python3
"""Checks KiCad's exported S-expression netlist against review requirements.
Run from the project directory: python validation/check_connections.py
Re-export the netlist first after any schematic change. No third-party modules.
"""
import json,re,pathlib
P=pathlib.Path(__file__).resolve().parent.parent

def parse(s):
 root=[];stack=[root]
 for token in re.findall(r'"(?:\\.|[^"\\])*"|[()]|[^\s()]+',s):
  if token=='(':
   node=[];stack[-1].append(node);stack.append(node)
  elif token==')':stack.pop()
  else:stack[-1].append(json.loads(token) if token.startswith('"') else token)
 return root[0]
def kids(node,key):return [x for x in node if isinstance(x,list) and x and x[0]==key]
def one(node,key):return kids(node,key)[0]
root=parse((P/'validation/exported.net').read_text())
nets={one(n,'name')[1].removeprefix('/'): {(one(p,'ref')[1],one(p,'pin')[1]) for p in kids(n,'node')} for n in kids(one(root,'nets'),'net')}
actual={node:net for net,nodes in nets.items() for node in nodes}
values={one(c,'ref')[1]:one(c,'value')[1] for c in kids(one(root,'components'),'comp')}
checks=0

def expect(ref,pin,net):
 global checks
 assert actual.get((ref,str(pin)))==net,(ref,pin,net,actual.get((ref,str(pin))))
 checks+=1

def value(ref,v):
 global checks
 assert values[ref]==v,(ref,values[ref],v)
 checks+=1
# Physical B-package supply pins; all stacked pins must appear in exported netlist.
for pin in [5,15,24,29,41,50,60,76,59,68,69,64]:expect('U1',pin,'+3V3')
for pin in [10,32,51,65]:expect('U1',pin,'+1V1')
for pin in [62,81]:expect('U1',pin,'GND')
expect('U1',61,'VREG_AVDD_F');expect('U1',63,'VREG_LX')
for ref,pins,v in [('L1',{'1':'VREG_LX','2':'+1V1'},'3.3uH'),('R3',{'1':'+3V3','2':'VREG_AVDD_F'},'33')]:
 value(ref,v)
 for pin,net in pins.items():expect(ref,pin,net)
for ref,net,v in [('C3','+3V3','4.7uF'),('C4','+1V1','4.7uF'),('C5','VREG_AVDD_F','4.7uF'),('C20','+1V1','4.7uF')]+[(f'C{i}','+3V3','100nF') for i in range(6,17)]+[(f'C{i}','+1V1','100nF') for i in range(17,20)]:
 value(ref,v);expect(ref,1,net);expect(ref,2,'GND')
for pin,net in {1:'VBUS_5V',3:'VBUS_5V',2:'GND',5:'+3V3'}.items():expect('U2',pin,net)
assert actual['U2','4'].startswith('unconnected-')
# USB cable polarity through the actual ESD channels and series resistors.
for ref,pin,net in [('J1',3,'USB_DP_CONN'),('J1',2,'USB_DM_CONN'),('J1',1,'VBUS_5V'),('J1',5,'GND'),('J1','SH','GND'),('U3',1,'USB_DP_CONN'),('U3',6,'USB_DP_ESD'),('R1',1,'USB_DP_ESD'),('R1',2,'USB_DP'),('U1',67,'USB_DP'),('U3',3,'USB_DM_CONN'),('U3',4,'USB_DM_ESD'),('R2',1,'USB_DM_ESD'),('R2',2,'USB_DM'),('U1',66,'USB_DM'),('U3',5,'VBUS_5V'),('U3',2,'GND')]:expect(ref,pin,net)
value('R1','27');value('R2','27')
for ref,pin,net in [('U1',35,'RUN'),('R5',1,'+3V3'),('R5',2,'RUN'),('SW1',1,'RUN'),('SW1',2,'GND'),('U1',75,'BOOT_CS'),('R6',1,'BOOT_CS'),('R6',2,'BOOT_SW'),('SW2',1,'BOOT_SW'),('SW2',2,'GND')]:expect(ref,pin,net)
value('R5','10k');value('R6','1k')
for ref,pin,net in [('U1',30,'XIN'),('U1',31,'XOUT'),('Y1',1,'XIN'),('Y1',3,'XTAL_OUT'),('Y1',2,'GND'),('Y1',4,'GND'),('R4',1,'XTAL_OUT'),('R4',2,'XOUT'),('C21',1,'XIN'),('C22',1,'XTAL_OUT'),('C21',2,'GND'),('C22',2,'GND')]:expect(ref,pin,net)
value('R4','1k');value('C21','15pF');value('C22','15pF')
for pin,net in enumerate(['+3V3','SWDIO','SWCLK','RUN','GND'],1):expect('J6',pin,net)
expect('U1',33,'SWCLK');expect('U1',34,'SWDIO')
# Published RP2354B pad sequence by GPIO index (A-package sequence differs).
gpio_pads=[77,78,79,80,1,2,3,4,6,7,8,9,11,12,13,14,16,17,18,19,20,21,22,23,25,26,27,28,36,37,38,39,40,42,43,44,45,46,47,48,49,52,53,54,55,56,57,58]
for gpio,pad in enumerate(gpio_pads):
 expect('U1',pad,f'GPIO{gpio}');expect(f'J{2+gpio//12}',gpio%12+1,f'GPIO{gpio}')
 assert nets[f'GPIO{gpio}']=={('U1',str(pad)),(f'J{2+gpio//12}',str(gpio%12+1))}
for ref in ['J2','J3','J4','J5']:expect(ref,13,'+3V3');expect(ref,14,'GND')
for pin in [70,71,72,73,74]:assert actual['U1',str(pin)].startswith('unconnected-')
assert {p for r,p in actual if r=='U1'}=={str(p) for p in range(1,82)}
# Project-local footprint files must have physical pads matching every symbol pin.
for c in kids(one(root,'components'),'comp'):
 ref=one(c,'ref')[1];fp=one(c,'footprint')[1]
 cat,name=fp.split(':');f=P/'footprints'/(cat+'.pretty')/(name+'.kicad_mod')
 data=parse(f.read_text());pads={x[1] for x in kids(data,'pad') if x[1]}
 required={p for r,p in actual if r==ref}
 assert required<=pads,(ref,required-pads)
 checks+=1
message=f'PASS: {checks} connection/value/footprint checks; all 48 GPIO headers; all 81 MCU pads accounted for.\n'
print(message,end='')
(P/'validation/Connection_Checks.txt').write_text(message+'Uses the exported netlist; re-export and rerun after edits.\nDoes not establish PCB layout quality or hardware operation.\n')
