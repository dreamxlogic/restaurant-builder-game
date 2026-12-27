import sys; sys.argv=['x','shrimp','42','6']
from cook import *
import bpy
go,names=V_(); go('hard'); nt=SHR.node_tree; b=[n for n in nt.nodes if n.type=='BSDF_PRINCIPLED'][0]
for n in('Subsurface Weight','Subsurface Scale','Subsurface Radius','Coat Weight','Transmission Weight','Sheen Weight'): i=b.inputs[n]; print('IN',n,i.is_linked,tuple(i.default_value) if hasattr(i.default_value,'__len__') else i.default_value)
em=nt.nodes.new('ShaderNodeEmission'); nt.links.new(b.inputs['Base Color'].links[0].from_socket,em.inputs['Color']); out=[n for n in nt.nodes if n.type=='OUTPUT_MATERIAL'][0]; nt.links.new(em.outputs[0],out.inputs[0]); shoot('t/s3.png',42,6)
at=nt.nodes.new('ShaderNodeAttribute'); at.attribute_name='ch'; nt.links.new(at.outputs['Fac'],em.inputs['Color']); shoot('t/s4.png',42,6)
