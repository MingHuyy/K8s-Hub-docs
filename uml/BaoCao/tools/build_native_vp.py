
"""Build native editable Visual Paradigm XML from the audited diagram set.
Uses VP's documented XML import, not project database writes.
"""
from pathlib import Path
import xml.etree.ElementTree as E
import re,math,hashlib,json,copy,sys
sys.stdout.reconfigure(encoding="utf-8")
R=Path(__file__).resolve().parents[3]/"latex"
OUT=Path(__file__).resolve().parents[2]
NS="http://www.visual-paradigm.com/product/vpuml/modelexporter"
def uid(s):return hashlib.sha256(("k8shub-report-20261202:"+s).encode()).hexdigest()[:16]
def load(p):
 r=E.parse(p).getroot()
 for e in r.iter():e.tag=e.tag.split("}")[-1]
 return r
base=load(Path(__file__).parent/"reference-project.xml")
dbmodels={m.get("name"):m for m in base.iter("Model") if m.get("modelType")=="DBTable"}
dbrels=[m for m in base.iter("Model") if m.get("modelType")=="DBForeignKey"]
root=E.Element("Project",{"xmlns":NS,"name":"K8s-Hub","exporterVersion":"16.1","umlVersion":"2.x"})
models=E.SubElement(root,"Models"); diagrams=E.SubElement(root,"Diagrams")
allmodels={}
ACTIVE_PARENT=None
def prop(parent,name,value=None,typ="StringProperty"):
 p=E.SubElement(parent,typ,{"name":name,"displayName":name})
 if value is not None:p.set("value",str(value).lower() if isinstance(value,bool) else str(value))
 return p
def ref(parent,name,id):E.SubElement(prop(parent,name,typ="ModelRefProperty"),"ModelRef",{"id":id})
def model(kind,name,key,parent=None):
 a={"id":uid(key),"modelType":kind,"displayModelType":kind,"composite":"true" if kind in ["Attribute","Operation","AssociationEnd","MessageEnd"] else "false","considerDefaultProperties":"false"}
 if name:a["name"]=name
 m=E.SubElement(parent if parent is not None else (ACTIVE_PARENT if ACTIVE_PARENT is not None else models),"Model",a)
 p=E.SubElement(m,"ModelProperties");prop(p,"modelType",kind)
 prop(p,"name",name)
 allmodels[m.get("id")]=m
 return m
def children(m):
 c=m.find("ChildModels")
 return c if c is not None else E.SubElement(m,"ChildModels")
def text(e):return "\n".join("".join(t.itertext()) for t in e.iter("text"))
def num(e,k,d=0):return float(e.get(k,str(d)))
def bounds(e):
 t=e.tag
 if t=="rect":return num(e,"x"),num(e,"y"),num(e,"width"),num(e,"height")
 if t=="ellipse":return num(e,"cx")-num(e,"rx"),num(e,"cy")-num(e,"ry"),2*num(e,"rx"),2*num(e,"ry")
 if t in ("polygon","polyline"):
  a=list(map(float,re.findall(r"-?\d+(?:\.\d+)?",e.get("points",""))));xs=a[::2];ys=a[1::2]
  return min(xs),min(ys),max(xs)-min(xs),max(ys)-min(ys)
 if t=="path":
  pp=pointlist(e.get("d",""))
  if pp:
   xs=[p[0] for p in pp];ys=[p[1] for p in pp];return min(xs),min(ys),max(xs)-min(xs),max(ys)-min(ys)
 return None
def pointlist(path):
 toks=re.findall(r"[MLCQZmlcqz]|-?\d+(?:\.\d+)?",path);out=[];i=0;cur=(0,0);cmd="M"
 while i<len(toks):
  if toks[i].isalpha():cmd=toks[i].upper();i+=1
  if cmd=="Z":break
  n={"M":2,"L":2,"C":6,"Q":4}.get(cmd)
  if n is None or i+n>len(toks):break
  try:a=list(map(float,toks[i:i+n]))
  except ValueError:break
  i+=n
  if cmd in ["M","L"]:cur=(a[0],a[1]);out.append(cur);cmd="L"
  elif cmd=="C":
   start=cur
   for k in range(1,7):
    t=k/6;q=1-t;out.append((q**3*start[0]+3*q*q*t*a[0]+3*q*t*t*a[2]+t**3*a[4],q**3*start[1]+3*q*q*t*a[1]+3*q*t*t*a[3]+t**3*a[5]))
   cur=(a[4],a[5])
  elif cmd=="Q":
   start=cur
   for k in range(1,5):
    t=k/4;q=1-t;out.append((q*q*start[0]+2*q*t*a[0]+t*t*a[2],q*q*start[1]+2*q*t*a[1]+t*t*a[3]))
   cur=(a[2],a[3])
 return out
class Diagram:
 def __init__(self,key,title,kind):
  global ACTIVE_PARENT
  ACTIVE_PARENT=None
  group=model("Package",title,key+"/scope")
  ACTIVE_PARENT=children(group)
  self.key=key;self.title=title;self.items={};self.count=0
  self.e=E.SubElement(diagrams,"Diagram",{"name":title,"id":uid(key+"/diagram"),"diagramType":kind,"displayDiagramType":kind,"connectorStyle":"Oblique","documentation":"Báo cáo K8s-Hub; đối chiếu mã nguồn d4919eb. Mỗi phần tử là đối tượng chỉnh sửa được.","imageWidth":"0","imageHeight":"0","imageScale":"1.0","trimmedHeight":"0","trimmedWidth":"0"})
  self.props=E.SubElement(self.e,"DiagramProperties");self.sh=E.SubElement(self.e,"Shapes");self.co=E.SubElement(self.e,"Connectors")
  prop(self.props,"showSequenceNumbers",False,"BooleanProperty")
 def shape(self,kind,name,b,key=None,mid=None,parent=None,color=None):
  key=key or name;self.count+=1;mid=mid or model(kind,name,self.key+"/"+key).get("id")
  x,y,w,h=b;x+=30;y+=30
  attrs={"shapeType":kind,"name":name,"id":uid(self.key+"/shape/"+key),"model":mid,"x":str(round(x)),"y":str(round(y)),"width":str(max(12,round(w))),"height":str(max(8,round(h))),"zorder":str(self.count+10)}
  s=E.SubElement(parent if parent is not None else self.sh,"Shape",attrs);p=E.SubElement(s,"DiagramElementProperties");ref(p,"metaModelElement",mid)
  for a in ["x","y","width","height","zorder"]:prop(p,"zOrder" if a=="zorder" else a,attrs[a],"IntegerProperty")
  prop(p,"requestDefaultSize",False,"BooleanProperty");prop(p,"foreground","Cr:0,0,0,255","ColorProperty")
  color=color or ("Cr:122,207,245,255" if kind in ["Class","UseCase","InteractionLifeLine"] else "Cr:255,255,255,255")
  if kind in ["System","Package","CombinedFragment","InteractionOperand"]:color="Cr:255,255,255,0"
  if kind in ["InitialNode","ForkNode","JoinNode","InitialPseudoState"]:color="Cr:0,0,0,255"
  prop(p,"background",color,"ColorProperty");prop(p,"modelElementNameAlignment",4,"IntegerProperty")
  E.SubElement(s,"ElementFont",{"color":"Cr:0,0,0,255","name":"Arial","size":"12","style":"0"})
  E.SubElement(E.SubElement(s,"Line",{"color":"Cr:0,0,0,255","weight":"0.75","transparency":"0","cap":"0"}),"Stroke")
  E.SubElement(s,"Caption",{"x":"2","y":"0","width":str(max(10,round(w)-4)),"height":str(max(10,round(h)-2)),"visible":"false" if kind in ["CombinedFragment","InteractionOperand"] else "true","side":"FreeMove","internalWidth":"-2147483648","internalHeight":"-2147483648"})
  E.SubElement(s,"FillColor",{"color":color,"style":"1","transparency":"100" if color.endswith(",0") else "0","type":"1"})
  self.items[key]=(s,allmodels.get(mid),b)
  return s
 def relation(self,kind,a,b,pts,name="",mult=("", ""),aggregation="None",returning=False,mid=None,key=None,label=None):
  if a not in self.items or b not in self.items:return None
  sa,ma,ba=self.items[a];sb,mb,bb=self.items[b];key=key or "link"+str(len(self.co));mid=mid or uid(self.key+"/"+key)
  if mid not in allmodels:
   m=model(kind,name,self.key+"/"+key);mid=m.get("id");p=m.find("ModelProperties")
   if kind in ["Association","Message"]:
    ref(p,"endRelationshipFromMetaModelElement",sa.get("model"));ref(p,"endRelationshipToMetaModelElement",sb.get("model"))
    for side,target,mul in [("FromEnd",sa,mult[0]),("ToEnd",sb,mult[1])]:

     em=model("MessageEnd" if kind=="Message" else "AssociationEnd","",self.key+"/"+key+"/"+side,E.SubElement(m,side));ep=em.find("ModelProperties");ref(ep,"EndModelElement",target.get("model"))
     if kind=="Association":
      prop(ep,"multiplicity",mul or "Unspecified");prop(ep,"navigable","Unspecified");prop(ep,"aggregationKind",aggregation if side=="FromEnd" else "None")
    if kind=="Message":
     prop(p,"type","Message");prop(p,"asynchronous",False,"BooleanProperty")
     if returning:
      model("ActionTypeReturn","",self.key+"/"+key+"/return",prop(p,"actionType",typ="ModelProperty"))
   else:
    ref(p,"from",sa.get("model"));ref(p,"to",sb.get("model"))
    if kind=="ControlFlow" and name:prop(p,"guard",name)
   # Register semantic relationship ends as well as the diagram connector.
   cat="End" if kind in ["Association","Message"] else "Simple"
   for target,dr in [(ma,"From"),(mb,"To")]:
    if target is not None:E.SubElement(E.SubElement(target,dr+cat+"Relationships"),"RelationshipRef",{"id":mid,"from":sa.get("model"),"to":sb.get("model")})
  pp=[(x+30,y+30) for x,y in pts]
  if len(pp)<2:return None
  xs=[p[0] for p in pp];ys=[p[1] for p in pp]
  c=E.SubElement(self.co,"Connector",{"shapeType":kind,"connectorStyle":"Follow Diagram","from":sa.get("id"),"to":sb.get("id"),"name":name,"id":uid(self.key+"/connector/"+key),"model":mid,"x":str(round(min(xs))),"y":str(round(min(ys))),"width":str(max(1,round(max(xs)-min(xs)))),"height":str(max(1,round(max(ys)-min(ys)))),"zorder":"500"})
  p=E.SubElement(c,"DiagramElementProperties");ref(p,"metaModelElement",mid)
  for a1 in ["x","y","width","height"]:prop(p,a1,c.get(a1),"IntegerProperty")
  prop(p,"connectorStyle",3,"IntegerProperty");prop(p,"showConnectorName",2 if name else 1,"IntegerProperty")
  E.SubElement(c,"ElementFont",{"color":"Cr:0,0,0,255","name":"Arial","size":"12","style":"0"})
  st=E.SubElement(E.SubElement(c,"Line",{"cap":"0","color":"Cr:0,0,0,255","transparency":"0","weight":"0.75"}),"Stroke")
  if returning:st.set("dash","5.0,5.0")
  if label:
   lx,ly,lw,lh=label;lx+=30;ly+=30;lw+=45;lh+=6
  else:
   lx=(min(xs)+max(xs))/2;ly=(min(ys)+max(ys))/2-18;lw=max(70,min(260,len(name)*8));lh=18*(name.count("\n")+1)
  E.SubElement(c,"Caption",{"x":str(round(lx)),"y":str(round(ly)),"width":str(round(lw)),"height":str(round(lh)),"visible":"true" if name else "false","side":"None","internalWidth":"-2147483648","internalHeight":"-2147483648"})
  ps=E.SubElement(c,"Points")
  for x,y in pp:E.SubElement(ps,"Point",{"x":str(round(x)),"y":str(round(y))})
  return mid
def svg(key):return load(R/"figures"/(key+".svg"))
def source(key):return (OUT/"BaoCao"/"PlantUML"/(key+".puml")).read_text(encoding="utf-8").splitlines()
def labelbox(g):
 ts=list(g.iter("text"))
 if not ts:return None
 xs=[num(x,"x") for x in ts];ys=[num(x,"y") for x in ts]
 return min(xs),min(ys)-13,max(num(x,"textLength",len(x.text or "")*7) for x in ts)+12,max(18,max(ys)-min(ys)+18)
titles={
"01-use-case":"BC 01 - Use case tổng quát","02-domain":"BC 02 - Lớp phân tích","03-component":"BC 03 - Kiến trúc thành phần",
"04-class-chat":"BC 04 - Lớp Chat","05-class-approval":"BC 05 - Lớp phê duyệt","06-class-rca":"BC 06 - Lớp RCA",
"07-activity-chat":"BC 07 - Hoạt động Chat","08-activity-approval":"BC 08 - Hoạt động phê duyệt","09-activity-rca":"BC 09 - Vòng đời RCA",
"10-sequence-chat":"BC 10 - Tuần tự Chat","11-sequence-proposal":"BC 11 - Tuần tự tạo đề xuất","12-sequence-decision":"BC 12 - Tuần tự quyết định",
"13-sequence-rca":"BC 13 - Tuần tự RCA","14-deployment":"BC 14 - Triển khai","15-state-approval":"BC 15 - Trạng thái phê duyệt",
"16-erd-core":"BC 16 - ERD nghiệp vụ lõi","17-erd-tools":"BC 17 - ERD công cụ MCP","18-erd-skills":"BC 18 - ERD kỹ năng",
"19-erd-settings":"BC 19 - ERD cấu hình trọng số","20-activity-evidence":"BC 20 - Thu thập bằng chứng RCA",
"23-erd-chat":"BC 23 - ERD tài khoản hội thoại","24-erd-rca":"BC 24 - ERD phê duyệt RCA",
"21-sequence-agent":"BC 21 - Tuần tự vòng Agent","22-sequence-report":"BC 22 - Tuần tự báo cáo RCA"}
def static(key):
 s=svg(key);lines=source(key);isdb="erd-" in key;isclass="class-" in key or key=="02-domain";state=key=="15-state-approval"
 kind="ERDiagram" if isdb else "ClassDiagram" if isclass else "StateDiagram" if state else "UseCaseDiagram" if "use-case" in key else "DeploymentDiagram" if "deployment" in key else "ComponentDiagram"
 d=Diagram(key,titles[key],kind);alias={}
 for g in s.iter("g"):
  if g.get("class") not in ["cluster","entity","start_entity","end_entity"]:continue
  ln=int(g.get("data-source-line","0"));line=lines[ln] if ln<len(lines) else ""
  if line.strip().startswith("note") or g.get("data-qualified-name","").startswith("GMN"):continue
  q=g.get("data-qualified-name","");key1=q.split(".")[-1] or g.get("id")
  geoms=[x for x in g if x.tag in ["rect","ellipse","polygon","path"] and x.get("fill")!="none"]
  if not geoms:continue
  rect=next((x for x in geoms if x.tag=="rect"),geoms[0]);b=bounds(rect)
  if not b:continue
  name=text(g);stype="Class"
  if isdb:stype="DBTable";name=q
  elif isclass:
   mm=re.search(r'(?:class|interface|enum)\s+(?:"([^"]+)"|\w+)',line)
   name=(mm[1] if mm and mm[1] else (re.search(r'(?:class|interface|enum)\s+(\w+)',line)[1] if mm else name.split("\n")[0]))
  elif state:
   stype="InitialPseudoState" if g.get("class")=="start_entity" else "FinalState2" if g.get("class")=="end_entity" else "State2"
  else:
   m=re.match(r'\s*(actor|usecase|component|node|artifact|database|cloud|package|rectangle)',line)
   stype={"actor":"Actor","usecase":"UseCase","component":"Component","node":"Node","artifact":"Artifact","database":"Node","cloud":"Node","package":"Package","rectangle":"System"}.get(m[1] if m else "","Component")
  if stype in ["Actor","UseCase","Component","Artifact","Node","Package","System"]:
   m=re.search(r'"([^"]+)"',line)
   if m:name=m[1].replace(r"\n","\n")
  if stype=="Actor":
   lb=labelbox(g);x,y,w,h=b
   b=(min(x,lb[0]),y,max(50,(lb[0]+lb[2])-min(x,lb[0])),48) if lb else (x,y,55,48)
  if stype=="DBTable":
   if name not in dbmodels:continue
   old=dbmodels[name];mid=old.get("id")
   shape=d.shape(stype,name,b,key1,mid=mid,color="Cr:255,204,153,255")
   p=shape.find("DiagramElementProperties");prop(p,"showColumnsMode",5,"IntegerProperty");hp=prop(p,"hiddenColumnIds",typ="StringArrayProperty")
   # Show the selected fields from the audited PlantUML ERD; retain every column in the model.
   shown={x.strip().split(":")[0].strip() for x in lines[ln+1:] if False}
   block=[];j=ln+1
   while j<len(lines) and "}" not in lines[j]:block.append(lines[j]);j+=1
   shown={x.strip().split(":")[0].strip() for x in block}
   for col in old.iter("Model"):

    if col.get("modelType")=="DBColumn" and col.get("name") not in shown:E.SubElement(hp,"Value",{"value":col.get("id")})
   prop(p,"showColumnStereotypes",0,"IntegerProperty")
  else:
   shape=d.shape(stype,name,b,key1)
   if stype=="Class":
    m=d.items[key1][1];child=children(m);j=ln+1
    while j<len(lines) and "}" not in lines[j]:
     a=lines[j].strip().lstrip("+")
     if a:
      if "()" in a:
       model("Operation",a.replace("()",""),key+"/"+key1+"/"+str(j),child)
      else:
       n,_,ty=a.partition(":");at=model("Attribute",n.strip(),key+"/"+key1+"/"+str(j),child);ap=at.find("ModelProperties")
       if ty:E.SubElement(prop(ap,"type",typ="TextModelProperty"),"StringValue",{"value":ty.strip()})
       prop(ap,"visibility","public")
     j+=1
    p=shape.find("DiagramElementProperties")
    for n in ["showAttributeType","showOperationType","showEmptyCompartments","showAttributeVisibility","showOperationVisibility"]:prop(p,n,1 if "Type" in n else 0,"IntegerProperty")
  alias[g.get("id")]=key1
 for g in s.iter("g"):
  if g.get("class")!="link":continue
  a=alias.get(g.get("data-entity-1"));b=alias.get(g.get("data-entity-2"))
  if not a or not b:continue
  path=next(iter(g.iter("path")),None)
  if path is None:continue
  pts=pointlist(path.get("d",""));typ=g.get("data-link-type","");name=text(g);mult=["",""]
  if isdb:
   fkname=next((x for x in name.split("\n") if x not in ["0..1","0..*","1","*"]),name)
   # Find the actual FK object using target table and attribute, not a new association.
   child=dbmodels.get(b);parent=dbmodels.get(a);match=None
   for rel in dbrels:
    p=rel.find("ModelProperties")
    f=p.find("./ModelRefProperty[@name='from']/ModelRef");t=p.find("./ModelRefProperty[@name='to']/ModelRef")
    if f is not None and t is not None and f.get("id")==parent.get("id") and t.get("id")==child.get("id") and fkname in (rel.get("name") or ""):match=rel;break
   if match is not None:d.relation("DBForeignKey",a,b,pts,mid=match.get("id"),key=g.get("id"),name="")
   continue
  src=lines[int(g.get("data-source-line","0"))]
  quoted=re.findall(r'"([^"]*)"',src)
  if quoted:mult=quoted[:2]+[""]*(2-len(quoted[:2]))
  name="\n".join(x for x in name.split("\n") if x not in mult)
  k="Generalization" if typ=="extension" else "Association" if typ in ["association","composition","aggregation"] else "Dependency"
  if state:k="Transition2"
  if "<<include>>" in name:k="Include";name=""
  if "<<extend>>" in name:k="Extend";name=""
  if k=="Generalization":a,b=b,a;pts=list(reversed(pts))
  aggregation="Composited" if typ=="composition" else "Aggregation" if typ=="aggregation" else "None"
  d.relation(k,a,b,pts,name,mult,aggregation,key=g.get("id"),label=labelbox(g))
 return d



def sequence(key):
 s=svg(key);lines=source(key);d=Diagram(key,titles[key],"InteractionDiagram");parts={};msgs=[]
 H=float(s.get("height").replace("px",""))
 for g in s.iter("g"):
  if g.get("class")!="participant participant-head":continue
  a=g.get("data-entity-uid");name=text(g);ln=int(g.get("data-source-line","0"))
  kind="InteractionActor" if lines[ln].strip().startswith("actor") else "InteractionLifeLine"
  geoms=[x for x in g if x.tag in ["rect","path"] and x.get("fill")!="none"]
  if geoms:b=bounds(geoms[0]);cx=b[0]+b[2]/2;top=b[1];w=max(75,b[2])
  else:
   ell=next(iter(g.iter("ellipse")),None);cx=num(ell,"cx") if ell is not None else 20;top=0;w=max(75,labelbox(g)[2])
  sh=d.shape(kind,name,(cx-w/2,top,w,H-top),a)
  prop(sh.find("DiagramElementProperties"),"showClassifier",False,"BooleanProperty")
  parts[a]=a
 for g in s.iter("g"):
  if g.get("class")!="message":continue
  a=parts.get(g.get("data-entity-1"));b=parts.get(g.get("data-entity-2"))
  if not a or not b:continue
  ls=list(g.iter("line"))
  if not ls:continue
  pts=[(num(ls[0],"x1"),num(ls[0],"y1"))]
  for line in ls:
   p=(num(line,"x2"),num(line,"y2"))
   if p not in pts:pts.append(p)
  if a==b:
   cx=pts[0][0];yy=pts[0][1];pts=[(cx,yy),(cx+35,yy),(cx+35,yy+15),(cx,yy+15)]
  if a!=b:
   ab=d.items[a][2];cx=ab[0]+ab[2]/2
   if abs(pts[0][0]-cx)>abs(pts[-1][0]-cx):pts=list(reversed(pts))
  ln=int(g.get("data-source-line","0"));ret="-->" in lines[ln]
  mid=d.relation("Message",a,b,pts,text(g),returning=ret,key=g.get("id"),label=labelbox(g))
  if mid:prop(allmodels[mid].find("ModelProperties"),"sequenceNumber",str(len(msgs)+1))
  msgs.append((ln,pts[0][1],mid))
 # Activation bars are native Activation elements, not rectangular pictures.
 for idx,g in enumerate(s.iter("g")):
  if g.attrib or g.find("title") is None:continue
  rr=g.find("rect")
  if rr is not None and num(rr,"width")==10 and num(rr,"height")>20:
   d.shape("Activation","",bounds(rr),"activation"+str(idx),color="Cr:255,255,255,255")
 # Semantic combined fragments and operands, using the source block boundaries.
 stack=[];frags=[]
 for ln,line in enumerate(lines):
  mt=re.match(r"\s*(alt|opt|loop|group)\s+(.+)",line)
  if mt:stack.append({"start":ln,"kind":mt[1],"depth":len(stack),"ops":[(ln,mt[2])]})
  elif re.match(r"\s*else(?:\s|$)",line) and stack:stack[-1]["ops"].append((ln,line.strip()[4:].strip()))
  elif line.strip()=="end" and stack:
   f=stack.pop();f["end"]=ln;frags.append(f)
 W=float(s.get("width").replace("px",""))
 fragment_boxes=[]
 for el in s.iter("rect"):
  if el.get("fill")=="#FFFFFF" and "stroke:#000000" in el.get("style","") and num(el,"width")>100 and num(el,"height")>45:
   fragment_boxes.append(bounds(el))
 fragment_boxes.sort(key=lambda b:b[1])
 guard_texts=[el for el in s.iter("text") if (el.text or "").startswith("[")]
 for z,f in enumerate(sorted(frags,key=lambda x:x["start"])):
  chosen=[m for m in msgs if f["start"]<m[0]<f["end"]]
  if not chosen:continue
  yy=min(m[1] for m in chosen)-32;end=max(m[1] for m in chosen)+20;x=6+f["depth"]*7;w=W-x-8
  if len(fragment_boxes)==len(frags):
   x,yy,w,fh=fragment_boxes[z];end=yy+fh
  mm=model("CombinedFragment",f["kind"]+" "+f["ops"][0][1],key+"/fragment"+str(z));p=mm.find("ModelProperties");prop(p,"interactionOperator",f["kind"])
  rp=prop(p,"coveredLifeLines",typ="ModelRefsProperty")
  for a in parts:E.SubElement(rp,"ModelRef",{"id":d.items[a][0].get("model")})
  sh=d.shape("CombinedFragment","", (x,yy,w,end-yy),"fragment"+str(z),mm.get("id"));sh.set("zorder","1")
  ch=E.SubElement(sh,"ChildShapes")
  for k,(start,guard) in enumerate(f["ops"]):
   finish=f["ops"][k+1][0] if k+1<len(f["ops"]) else f["end"];sub=[m for m in chosen if start<m[0]<finish]
   if not sub:continue
   oy=yy if k==0 else min(m[1] for m in sub)-23;oe=(min(m[1] for m in chosen if m[0]>finish)-23) if k+1<len(f["ops"]) and any(m[0]>finish for m in chosen) else end
   if k>0:
    match=[tx for tx in guard_texts if (tx.text or "").strip("[]")==guard and yy<=num(tx,"y")<=end]
    if match:oy=num(match[0],"y")-12
   if k+1<len(f["ops"]):
    next_guard=f["ops"][k+1][1]
    match=[tx for tx in guard_texts if (tx.text or "").strip("[]")==next_guard and yy<=num(tx,"y")<=end]
    if match:oe=num(match[0],"y")-12
   op=model("InteractionOperand","Operand "+str(k+1),key+"/frag"+str(z)+"/op"+str(k),children(mm));pp=op.find("ModelProperties")
   refs=prop(pp,"messages",typ="ModelRefsProperty")
   for m in sub:E.SubElement(refs,"ModelRef",{"id":m[2]})
   gm=model("InteractionConstraint","",key+"/frag"+str(z)+"/guard"+str(k),prop(pp,"guard",typ="ModelProperty"));prop(gm.find("ModelProperties"),"constraint",guard)
   os=d.shape("InteractionOperand","",(x,oy,w,oe-oy),key+"/operand"+str(z)+"/"+str(k),op.get("id"),parent=ch);os.set("zorder","2")
 return d

def activity(key):
 s=svg(key);d=Diagram(key,titles[key],"ActivityDiagram");outer=s.find("g");els=list(outer);nodes=[];usedtext=set();lines=[];texts=list(s.iter("text"));counter=0
 for ix,e in enumerate(els):
  b=bounds(e)
  if b is None:continue
  x,y,w,h=b;kind=None
  if e.tag=="rect" and h<=10 and w>20:kind="ForkNode" if sum(k in ["ForkNode","JoinNode"] for _,k,_ in nodes)%2==0 else "JoinNode"
  elif e.tag=="rect" and num(e,"rx")>0:kind="ActivityAction"
  elif e.tag=="polygon" and e.get("fill")=="#FFFFFF":
   kind="DecisionNode" if len(re.findall(",",e.get("points","")))>4 or w>20 else "MergeNode"
  elif e.tag=="ellipse":
   if num(e,"rx")<8:continue
   kind="InitialNode" if num(e,"rx")==10 else "ActivityFinalNode"
  if not kind:continue
  if any(abs(y-n[2][1])<1 and abs(x-n[2][0])<1 for n in nodes):continue
  ts=[]
  if kind in ["ActivityAction","DecisionNode"]:
   for tx in texts:
    xx=num(tx,"x");yy=num(tx,"y")
    if x-1<=xx<x+w-1 and y-1<=yy<=y+h+1:ts.append(tx);usedtext.add(id(tx))
  name="\n".join(t.text or "" for t in ts);a="a"+str(counter);counter+=1
  if kind=="DecisionNode" and not name:kind="MergeNode"
  d.shape(kind,name,b,a);nodes.append((a,kind,b))
 # Recover each directed connector from the line graph, including elbows.
 for e in els:
  if e.tag=="line":
   lines.append(((num(e,"x1"),num(e,"y1")),(num(e,"x2"),num(e,"y2"))))
  elif e.tag=="path" and e.get("fill")=="none":
   p=pointlist(e.get("d",""))
   for a,b in zip(p,p[1:]):lines.append((a,b))
 def distpoint(p,b):
  x,y,w,h=b;xx=min(max(p[0],x),x+w);yy=min(max(p[1],y),y+h)
  return math.hypot(p[0]-xx,p[1]-yy)
 def at(p,exclude=None):
  cand=[(distpoint(p,b),a) for a,k,b in nodes if a!=exclude]
  v=min(cand) if cand else (999,None)
  return v[1] if v[0]<=10 else None
 def near(a,b):return math.dist(a,b)<=1.2
 # SVG line primitives are frequently sorted left-to-right even for arrows
 # pointing left. Reconstruct paths as undirected segments, then orient by
 # the actual arrowhead tip.
 tips=[]
 for el in els:
  if el.tag=="polygon" and el.get("fill")=="#000000":
   ps=list(map(float,re.findall(r"-?\\d+(?:\\.\\d+)?",el.get("points",""))))
   if len(ps)>=6:
    tip=(ps[2],ps[3]);base=((ps[0]+ps[4])/2,(ps[1]+ps[5])/2);tips.append((tip,(tip[0]-base[0],tip[1]-base[1])))
 routes={};seen_pairs=set()
 def reached(path,a,visited):
  end=path[-1];b=at(end,a)
  if b:
   def directed_tip(point,previous):
    vx,vy=point[0]-previous[0],point[1]-previous[1];vn=math.hypot(vx,vy)
    for tip,(dx,dy) in tips:
     dn=math.hypot(dx,dy)
     if math.dist(tip,point)<=12 and vn>0 and dn>0 and (vx*dx+vy*dy)/(vn*dn)>0.8:return True
    return False
   endtip=directed_tip(path[-1],path[-2]);starttip=directed_tip(path[0],path[1])
   if endtip and not starttip:routes.setdefault((a,b),path)
   elif not endtip and not starttip and path[-1][1]>path[0][1]:routes.setdefault((a,b),path)
   return
  if len(visited)>30:return
  for j,(p1,p2) in enumerate(lines):
   if j in visited:continue
   if near(p1,end):reached(path+[p2],a,visited|{j})
   elif near(p2,end):reached(path+[p1],a,visited|{j})
 for ix,(p1,p2) in enumerate(lines):
  for start,end in [(p1,p2),(p2,p1)]:
   a=at(start)
   if a:reached([start,end],a,{ix})
 if key=="07-activity-chat":
  loop=next((a for a,k,b in nodes if "Cần tiếp tục" in d.items[a][0].get("name","") ),None)
  for (a,b),path in list(routes.items()):
   if a==loop and d.items[b][0].get("shapeType")=="MergeNode":
    del routes[(a,b)];routes[(b,a)]=list(reversed(path))
 for ix,((a,b),path) in enumerate(routes.items()):
  name=""
  if d.items[a][0].get("shapeType")=="DecisionNode":
   first=path[0];unused=[(j,tx) for j,tx in enumerate(texts) if id(tx) not in usedtext and len(tx.text or "")<30]
   close=sorted((math.hypot(num(tx,"x")-first[0],num(tx,"y")-first[1]),j,tx) for j,tx in unused)
   if close and close[0][0]<65:name=close[0][2].text or ""
  d.relation("ControlFlow",a,b,path,name,key="flow"+str(ix))

 return d


# Reuse the complete existing physical ERD models and their FK identities.
for m in dbmodels.values():allmodels[m.get("id")]=m
for m in dbrels:allmodels[m.get("id")]=m
built=[]
for key in titles:
 if key.startswith(("07-","08-","09-","20-")):d=activity(key)
 elif key.startswith(("10-","11-","12-","13-","21-","22-")):d=sequence(key)
 else:d=static(key)
 built.append({"key":key,"name":titles[key],"id":d.e.get("id"),"shapes":len(list(d.e.iter("Shape"))),"connectors":len(d.co)})
# Header geometry is essential to native class/ERD compartment rendering.
for dg in diagrams:
 for sh in dg.iter("Shape"):
  pp=sh.find("DiagramElementProperties");kind=sh.get("shapeType")
  for c in list(sh):
   if c.tag=="Caption":sh.remove(c)
  for v in list(pp):
   if v.get("name")=="modelElementNameAlignment":pp.remove(v)
  if kind in ["InteractionActor","InteractionLifeLine","Activation","CombinedFragment","InteractionOperand"]:continue
  x,y,w,h=[int(sh.get(k)) for k in ["x","y","width","height"]]
  header=kind in ["Class","DBTable","Node","Package","System"]
  caph=20 if header else h
  side="InsideNorth" if header else "Center"
  prop(pp,"modelElementNameAlignment",4,"IntegerProperty")
  E.SubElement(sh,"Caption",{"x":"2","y":"0","width":str(w-4),"height":str(caph),"visible":"false" if kind in ["ForkNode","JoinNode","MergeNode","InitialNode","InitialPseudoState","ActivityFinalNode","FinalState2"] else "true","side":"FreeMove","internalWidth":"-2147483648","internalHeight":"-2147483648"})
# Some VP types use absolute caption coordinates, while class and action compartments use local coordinates.
for dg in diagrams:
 for sh in dg.iter("Shape"):
  kind=sh.get("shapeType");cap=sh.find("Caption")
  if kind=="DecisionNode":
   sh.set("y",str(int(sh.get("y"))-7));sh.set("height",str(int(sh.get("height"))+14))
   for pp in sh.find("DiagramElementProperties"):
    if pp.get("name") in ["y","height"]:pp.set("value",sh.get(pp.get("name")))
  if kind in ["State2","DecisionNode","Actor"] and cap is not None:
   cap.set("side","None");cap.set("x",sh.get("x"));cap.set("y",str(int(sh.get("y"))+(int(sh.get("height"))+4 if kind=="Actor" else 0)))
  if kind=="Actor" and cap is not None:cap.set("height","18")
  if kind=="DecisionNode" and cap is not None:cap.set("height",sh.get("height"))
 if dg.get("diagramType")=="ClassDiagram":
  for sh in dg.iter("Shape"):
   for k in ["x","width"]:sh.set(k,str(round(int(sh.get(k))*1.4)))
   for pp in sh.find("DiagramElementProperties"):
    if pp.get("name") in ["x","width"]:pp.set("value",sh.get(pp.get("name")))
   cap=sh.find("Caption")
   if cap is not None:cap.set("width",str(round(int(cap.get("width"))*1.4)))
  for con in dg.iter("Connector"):
   for k in ["x","width"]:con.set(k,str(round(int(con.get(k))*1.4)))
   for pp in con.find("DiagramElementProperties"):
    if pp.get("name") in ["x","width"]:pp.set("value",con.get(pp.get("name")))
   for pt in con.iter("Point"):pt.set("x",str(round(int(pt.get("x"))*1.4)))
   cap=con.find("Caption")
   if cap is not None:
    for k in ["x","width"]:cap.set(k,str(round(int(cap.get(k))*1.4)))

# A control-flow guard is displayed once, rather than both a name and a guard.
for mm in root.iter("Model"):
 if mm.get("modelType")=="ControlFlow":
  pp=mm.find("ModelProperties");name=pp.find("./StringProperty[@name='name']")
  guard=pp.find("./StringProperty[@name='guard']")
  if guard is not None and guard.get("value"):
   mm.set("name","")
   if name is not None:name.set("value","")

# Native containers put their title at the top; Artifact captions use canvas coordinates.
for dg in diagrams:
 for sh in dg.iter("Shape"):
  kind=sh.get("shapeType");pp=sh.find("DiagramElementProperties");cap=sh.find("Caption")
  if kind in ["Node","Package","System"]:
   for v in pp:
    if v.get("name")=="modelElementNameAlignment":v.set("value","1")
  if kind=="Artifact" and cap is not None:
   cap.set("side","None");cap.set("x",sh.get("x"));cap.set("y",str(int(sh.get("y"))+5));cap.set("height",str(max(18,int(sh.get("height"))-10)))
  if kind=="DecisionNode":sh.find("ElementFont").set("size","10")

# VP paints node surfaces over unparented artifacts: give contained artifacts native ChildShapes ownership.
for dg in diagrams:
 if dg.get("diagramType")!="DeploymentDiagram":continue
 shapes=dg.find("Shapes");containers=[sh for sh in shapes if sh.get("shapeType")=="Node"]
 for sh in list(shapes):
  if sh.get("shapeType")!="Artifact":continue
  x,y,w,h=[int(sh.get(k)) for k in ["x","y","width","height"]]
  candidates=[]
  for box in containers:
   bx,by,bw,bh=[int(box.get(k)) for k in ["x","y","width","height"]]
   if bx<=x and by<=y and x+w<=bx+bw+2 and y+h<=by+bh+2:candidates.append((bw*bh,box))
  if candidates:
   box=min(candidates,key=lambda z:z[0])[1];ch=box.find("ChildShapes")
   if ch is None:ch=E.SubElement(box,"ChildShapes")
   shapes.remove(sh);ch.append(sh)
   cap=sh.find("Caption")
   if cap is not None:
    cap.set("side","FreeMove");cap.set("x","2");cap.set("y","0");cap.set("height",str(h-2));cap.set("width",str(w-4))

# Keep the database node title fully visible in VP.
for dg in diagrams:
 if dg.get("diagramType")=="DeploymentDiagram":
  for sh in dg.iter("Shape"):
   if sh.get("shapeType")=="Node" and sh.get("name")=="PostgreSQL":
    sh.set("width",str(int(sh.get("width"))+30))
    for pp in sh.find("DiagramElementProperties"):
     if pp.get("name")=="width":pp.set("value",sh.get("width"))
    cap=sh.find("Caption")
    if cap is not None:cap.set("width",str(int(cap.get("width"))+30))
# Widen native sequence layouts and keep message labels strictly above arrows.
for dg in diagrams:
 if dg.get("diagramType")!="InteractionDiagram":continue
 factor=1.6
 for sh in dg.iter("Shape"):
  for attr in ["x","width"]:sh.set(attr,str(round(int(sh.get(attr))*factor)))
  for pp in sh.find("DiagramElementProperties"):
   if pp.get("name") in ["x","width"]:pp.set("value",sh.get(pp.get("name")))
  cap=sh.find("Caption")
  if cap is not None:
   for attr in ["x","width"]:cap.set(attr,str(round(int(cap.get(attr))*factor)))
 for con in dg.iter("Connector"):
  for attr in ["x","width"]:con.set(attr,str(round(int(con.get(attr))*factor)))
  for pp in con.find("DiagramElementProperties"):
   if pp.get("name") in ["x","width"]:pp.set("value",con.get(pp.get("name")))
  points=list(con.iter("Point"))
  for pt in points:pt.set("x",str(round(int(pt.get("x"))*factor)))
  cap=con.find("Caption")
  if cap is not None:
   nlines=con.get("name","").count("\n")+1
   cw=max(65,int(cap.get("width"))-25);ch=14*nlines+2
   xs=[int(pt.get("x")) for pt in points];ys=[int(pt.get("y")) for pt in points]
   cx=(min(xs)+max(xs))/2-cw/2
   if con.get("from")==con.get("to"):cx=min(xs)+8
   cap.set("x",str(round(cx)));cap.set("y",str(min(ys)-ch-5))
   cap.set("width",str(cw));cap.set("height",str(ch))

# Import a true model view; never embed an SVG/PNG as the diagram.
OUT.joinpath("BaoCao").mkdir(exist_ok=True)
E.indent(root)
E.ElementTree(root).write(OUT/"BaoCao"/"bao-cao-native.xml",encoding="utf-8",xml_declaration=True)
(OUT/"BaoCao"/"diagram-index.json").write_text(json.dumps(built,ensure_ascii=False,indent=2),encoding="utf-8")
(OUT/"BaoCao"/"diagram-list.txt").write_text("\n".join(x["name"] for x in built),encoding="utf-8")
print(json.dumps(built,ensure_ascii=False,indent=2))



