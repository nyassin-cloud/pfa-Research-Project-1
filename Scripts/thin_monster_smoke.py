"""Raymarched smoke volume: the cube is a transparent render boundary, not a visible demon mesh."""
import unreal, pathlib, json
LIB=unreal.MaterialEditingLibrary
path='/Game/ArabianRunner/Materials/M_JinnVolume'
mat=unreal.load_asset(path)
if not mat:
    mat=unreal.AssetToolsHelpers.get_asset_tools().create_asset('M_JinnVolume','/Game/ArabianRunner/Materials',unreal.Material,unreal.MaterialFactoryNew())
LIB.delete_all_material_expressions(mat)
mat.set_editor_property('blend_mode',unreal.BlendMode.BLEND_TRANSLUCENT)
mat.set_editor_property('shading_model',unreal.MaterialShadingModel.MSM_UNLIT)
mat.set_editor_property('two_sided',False)
custom=LIB.create_material_expression(mat,unreal.MaterialExpressionCustom,0,0)
custom.set_editor_property('output_type',unreal.CustomMaterialOutputType.CMOT_FLOAT4)
inputs=[]
nodes=[
 ('World',unreal.MaterialExpressionWorldPosition,''),
 ('Camera',unreal.MaterialExpressionCameraPositionWS,''),
 ('Center',unreal.MaterialExpressionObjectPositionWS,''),
 ('Bounds',unreal.MaterialExpressionObjectBounds,''),
 ('Time',unreal.MaterialExpressionTime,'')]
for name,cls,_ in nodes:
    inp=unreal.CustomInput()
    inp.set_editor_property('input_name',name)
    inputs.append(inp)
custom.set_editor_property('inputs',inputs)
for index,(name,cls,_) in enumerate(nodes):
    node=LIB.create_material_expression(mat,cls,-500,index*130)
    LIB.connect_material_expressions(node,'',custom,name)
code=r"""
struct SmokeField {
 float hash(float3 p) { return frac(sin(dot(p,float3(127.1,311.7,74.7)))*43758.5453); }
 float noise(float3 p) {
   float3 i=floor(p),f=frac(p); f=f*f*(3-2*f);
   return lerp(lerp(lerp(hash(i),hash(i+float3(1,0,0)),f.x),lerp(hash(i+float3(0,1,0)),hash(i+float3(1,1,0)),f.x),f.y),
               lerp(lerp(hash(i+float3(0,0,1)),hash(i+float3(1,0,1)),f.x),lerp(hash(i+float3(0,1,1)),hash(i+1),f.x),f.y),f.z);
 }
 float ell(float3 p,float3 c,float3 r) { return (length((p-c)/r)-1)*min(r.x,min(r.y,r.z)); }
 float density(float3 p,float time) {
   p.x+=.035*sin(p.z*9+time*1.7); p.y+=.025*sin(p.z*11-time);
   float head=ell(p,float3(0,0,.63),float3(.29,.24,.23));
   float chest=ell(p,float3(0,0,.12),float3(.33,.40,.43));
   float tail=ell(p,float3(.08,0,-.43),float3(.22,.19,.50));
   float arms=ell(p,float3(.04,abs(p.y)>.0 ? sign(p.y)*.48:.48,.04),float3(.19,.13,.37));
   float d=min(min(head,chest),min(tail,arms));
   float n=.67*noise(p*8+float3(time*.22,0,-time*.65))+.33*noise(p*19+float3(0,time*.3,-time));
   float silhouette=saturate((.12-d)*8);
   return silhouette*saturate((n-.24)*1.7)*.45;
 }
};
SmokeField f;
float3 size=max(Bounds,float3(1,1,1));
float3 ro=(Camera-Center)/size;
float3 wd=normalize(World-Camera);
float3 rd=wd/size;
float3 inv=1/(rd+float3(.0000001,.0000001,.0000001));
float3 ta=(-1-ro)*inv,tb=(1-ro)*inv;
float3 tn=min(ta,tb),tf=max(ta,tb);
float nearT=max(max(tn.x,tn.y),max(tn.z,0));
float farT=min(min(tf.x,tf.y),tf.z);
float stepT=max(0,farT-nearT)/40;
float trans=1; float3 sum=0;
for(int j=0;j<40;j++) {
 float3 p=ro+rd*(nearT+(j+.5)*stepT);
 float den=f.density(p,Time);
 float a=1-exp(-den*stepT/size.z*9.0);
 float light=.6+.4*saturate(p.z+.5);
 float3 color=float3(.018,.022,.030)*light;
 sum+=trans*a*color;
 trans*=1-a;
}
float alpha=1-trans;
return float4(sum/max(alpha,.0001),alpha);
"""
custom.set_editor_property('code',code)
rgb=LIB.create_material_expression(mat,unreal.MaterialExpressionComponentMask,600,0)
for prop,value in [('r',True),('g',True),('b',True),('a',False)]: rgb.set_editor_property(prop,value)
LIB.connect_material_expressions(custom,'',rgb,'')
LIB.connect_material_property(rgb,'',unreal.MaterialProperty.MP_EMISSIVE_COLOR)
alpha=LIB.create_material_expression(mat,unreal.MaterialExpressionComponentMask,600,150)
for prop,value in [('r',False),('g',False),('b',False),('a',True)]: alpha.set_editor_property(prop,value)
LIB.connect_material_expressions(custom,'',alpha,'')
LIB.connect_material_property(alpha,'',unreal.MaterialProperty.MP_OPACITY)
LIB.recompile_material(mat)
unreal.EditorAssetLibrary.save_loaded_asset(mat)

AR_RESULT={"smoke_thinned":True}
