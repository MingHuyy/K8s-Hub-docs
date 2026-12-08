"""Build native, editable Visual Paradigm XML for the Chapter 4 diagrams (BC 25-29).

Every shape, connector and label position is authored here; nothing is taken
from PlantUML. The output is imported with VP's documented ImportXML command
(see vp_ch4.py), so the diagrams live in K8s-Hub.vpp as ordinary UML elements
that can be edited in Visual Paradigm.

Facts shown in the diagrams were checked on lab1 on 07/12/2026 (app b9d406d,
GitOps 0fd28bf); see ../../../CLAUDE.md, section "Dữ kiện lab1".
"""
from pathlib import Path
import xml.etree.ElementTree as E
import hashlib
import json
import sys
import unicodedata

sys.stdout.reconfigure(encoding="utf-8")
HERE = Path(__file__).resolve().parent
OUT = HERE.parent  # uml/BaoCao
NS = "http://www.visual-paradigm.com/product/vpuml/modelexporter"
SEED = "k8shub-report-20261207-ch4:"  # distinct from BC 01-24 ids
DOC = "Báo cáo K8s-Hub, chương 4; dữ kiện đối chiếu trên lab1 ngày 07/12/2026 (ứng dụng b9d406d, GitOps 0fd28bf)."

WHITE = "Cr:255,255,255,255"
BLUE = "Cr:122,207,245,255"   # VP default used by BC 10-13 lifelines
BLACK = "Cr:0,0,0,255"
CLEAR = "Cr:255,255,255,0"
CONTAINERS = {"Node", "Package", "System"}
HIDDEN_CAPTION = {"ForkNode", "JoinNode", "MergeNode", "InitialNode", "ActivityFinalNode"}


def uid(s):
    return hashlib.sha256((SEED + s).encode()).hexdigest()[:16]


root = E.Element("Project", {"xmlns": NS, "name": "K8s-Hub", "exporterVersion": "16.1", "umlVersion": "2.x"})
models = E.SubElement(root, "Models")
diagrams = E.SubElement(root, "Diagrams")


def prop(parent, name, value=None, typ="StringProperty"):
    p = E.SubElement(parent, typ, {"name": name, "displayName": name})
    if value is not None:
        p.set("value", str(value).lower() if isinstance(value, bool) else str(value))
    return p


def ref(parent, name, mid):
    E.SubElement(prop(parent, name, typ="ModelRefProperty"), "ModelRef", {"id": mid})


def model(kind, name, key, parent):
    a = {"id": uid(key), "modelType": kind, "displayModelType": kind,
         "composite": "true" if kind == "MessageEnd" else "false",
         "considerDefaultProperties": "false"}
    if name:
        a["name"] = name
    m = E.SubElement(parent, "Model", a)
    p = E.SubElement(m, "ModelProperties")
    prop(p, "modelType", kind)
    prop(p, "name", name)
    return m


def sub(parent, tag):
    """Find or create a direct child element."""
    c = parent.find(tag)
    return c if c is not None else E.SubElement(parent, tag)


# Arial advance widths in 1/1000 em (regular). Accented Vietnamese letters use their base letter.
_ARIAL = dict(zip(" !\"#$%&'()*+,-./", [278, 278, 355, 556, 556, 889, 667, 191, 333, 333, 389, 584, 278, 333, 278, 278]))
_ARIAL.update(dict.fromkeys("0123456789", 556))
_ARIAL.update(zip(":;<=>?@[]_|", [278, 278, 584, 584, 584, 556, 1015, 278, 278, 556, 260]))
_ARIAL.update(zip("ABCDEFGHIJKLMNOPQRSTUVWXYZ", [667, 667, 722, 722, 667, 611, 778, 722, 278, 500, 667, 556, 833,
                                                 722, 778, 667, 778, 722, 667, 611, 722, 667, 944, 667, 667, 611]))
_ARIAL.update(zip("abcdefghijklmnopqrstuvwxyz", [556, 556, 500, 556, 556, 278, 556, 556, 222, 222, 500, 222, 833,
                                                 556, 556, 556, 556, 333, 500, 278, 556, 500, 722, 500, 500, 500]))
_ARIAL.update({"·": 278, "đ": 556, "Đ": 722})


def text_width(s, bold=False, size=12):
    """Width in px of the longest line, plus the padding VP keeps inside a caption."""
    def adv(ch):
        return _ARIAL.get(ch) or _ARIAL.get(unicodedata.normalize("NFD", ch)[0], 556)
    widest = max(sum(adv(c) for c in line) for line in s.split("\n"))
    return widest * size / 1000 * (1.08 if bold else 1.0) + 16


class Diagram:
    def __init__(self, key, title, kind):
        self.key, self.kind = key, kind
        self.scope = model("Package", title, key + "/scope", models)
        self.e = E.SubElement(diagrams, "Diagram", {
            "name": title, "id": uid(key + "/diagram"), "diagramType": kind,
            "displayDiagramType": kind, "connectorStyle": "Oblique", "documentation": DOC,
            "imageWidth": "0", "imageHeight": "0", "imageScale": "1.0",
            "trimmedHeight": "0", "trimmedWidth": "0"})
        props = E.SubElement(self.e, "DiagramProperties")
        prop(props, "showSequenceNumbers", False, "BooleanProperty")
        self.shapes = E.SubElement(self.e, "Shapes")
        self.connectors = E.SubElement(self.e, "Connectors")
        self.items = {}
        self.z = 10
        self.nlinks = 0
        self.nmsg = 0

    # ---- shapes -------------------------------------------------------
    def shape(self, kind, key, name, x, y, w, h, parent=None, own=False, fill=None, align=None):
        """parent: key of the container shape. own: the container's model also owns this model."""
        owner = self.items[parent]["model"] if (parent and own) else self.scope
        m = model(kind, name, self.key + "/" + key, sub(owner, "ChildModels"))
        mid = m.get("id")
        self.z += 1
        attrs = {"shapeType": kind, "name": name, "id": uid(self.key + "/shape/" + key), "model": mid,
                 "x": str(x), "y": str(y), "width": str(w), "height": str(h), "zorder": str(self.z)}
        host = sub(self.items[parent]["shape"], "ChildShapes") if parent else self.shapes
        s = E.SubElement(host, "Shape", attrs)
        p = E.SubElement(s, "DiagramElementProperties")
        ref(p, "metaModelElement", mid)
        for a in ("x", "y", "width", "height"):
            prop(p, a, attrs[a], "IntegerProperty")
        prop(p, "zOrder", attrs["zorder"], "IntegerProperty")
        prop(p, "requestDefaultSize", False, "BooleanProperty")
        prop(p, "foreground", BLACK, "ColorProperty")
        if fill is None:
            fill = {"InteractionLifeLine": BLUE, "Package": CLEAR, "System": CLEAR,
                    "InitialNode": BLACK, "ActivityFinalNode": BLACK,  # VP fills the inner dot with this
                    "ForkNode": BLACK, "JoinNode": BLACK}.get(kind, WHITE)
        prop(p, "background", fill, "ColorProperty")
        if align is None:
            align = 1 if kind in CONTAINERS else 4
        prop(p, "modelElementNameAlignment", align, "IntegerProperty")
        if kind == "InteractionLifeLine":
            prop(p, "showClassifier", False, "BooleanProperty")
        E.SubElement(s, "ElementFont", {"color": BLACK, "name": "Arial", "size": "12", "style": "0"})
        E.SubElement(E.SubElement(s, "Line", {"color": BLACK, "weight": "0.75", "transparency": "0", "cap": "0"}), "Stroke")
        cap = {"internalWidth": "-2147483648", "internalHeight": "-2147483648"}
        if kind in ("InteractionActor", "InteractionLifeLine"):
            cap = None  # VP lays out lifeline heads itself
        elif kind == "Actor":  # absolute caption under the stick figure
            cw = max(w, text_width(name))
            cap.update(x=str(round(x + w / 2 - cw / 2)), y=str(y + h + 4), width=str(round(cw)), height="18", side="None", visible="true")
        elif kind == "Artifact" and not parent:
            cap.update(x=str(x), y=str(y + 5), width=str(w - 4), height=str(max(18, h - 10)), side="None", visible="true")
        else:
            lines = name.count("\n") + 1
            caph = (16 * lines + 4) if kind in CONTAINERS else (h - 2)
            cap.update(x="2", y="0", width=str(w - 4), height=str(caph), side="FreeMove",
                       visible="false" if kind in HIDDEN_CAPTION else "true")
        if cap:
            E.SubElement(s, "Caption", cap)
        E.SubElement(s, "FillColor", {"color": fill, "style": "1", "transparency": "100" if fill.endswith(",0") else "0", "type": "1"})
        self.items[key] = {"shape": s, "model": m, "box": (x, y, w, h), "kind": kind}
        return s

    def center(self, key):
        x, y, w, h = self.items[key]["box"]
        return x + w / 2, y + h / 2

    # ---- connectors ---------------------------------------------------
    def link(self, kind, a, b, pts, name="", label=None, returning=False):
        """pts: absolute polyline. label: (x, y) top-left of the caption, or None for the default."""
        self.nlinks += 1
        key = f"link{self.nlinks}"
        A, B = self.items[a], self.items[b]
        am, bm = A["model"].get("id"), B["model"].get("id")
        m = model(kind, name, self.key + "/" + key, sub(self.scope, "ChildModels"))
        mid = m.get("id")
        p = m.find("ModelProperties")
        if kind == "Message":
            self.nmsg += 1
            ref(p, "endRelationshipFromMetaModelElement", am)
            ref(p, "endRelationshipToMetaModelElement", bm)
            for side, target in (("FromEnd", am), ("ToEnd", bm)):
                em = model("MessageEnd", "", self.key + "/" + key + "/" + side, E.SubElement(m, side))
                ref(em.find("ModelProperties"), "EndModelElement", target)
            prop(p, "type", "Message")
            prop(p, "asynchronous", False, "BooleanProperty")
            if returning:
                model("ActionTypeReturn", "", self.key + "/" + key + "/return", prop(p, "actionType", typ="ModelProperty"))
            prop(p, "sequenceNumber", str(self.nmsg))
            cat = "End"
        else:
            ref(p, "from", am)
            ref(p, "to", bm)
            cat = "Simple"
        for target, direction in ((A["model"], "From"), (B["model"], "To")):
            E.SubElement(sub(target, direction + cat + "Relationships"), "RelationshipRef", {"id": mid, "from": am, "to": bm})
        xs = [q[0] for q in pts]
        ys = [q[1] for q in pts]
        c = E.SubElement(self.connectors, "Connector", {
            "shapeType": kind, "connectorStyle": "Follow Diagram",
            "from": A["shape"].get("id"), "to": B["shape"].get("id"), "name": name,
            "id": uid(self.key + "/connector/" + key), "model": mid,
            "x": str(min(xs)), "y": str(min(ys)),
            "width": str(max(1, max(xs) - min(xs))), "height": str(max(1, max(ys) - min(ys))), "zorder": "500"})
        cp = E.SubElement(c, "DiagramElementProperties")
        ref(cp, "metaModelElement", mid)
        for k in ("x", "y", "width", "height"):
            prop(cp, k, c.get(k), "IntegerProperty")
        prop(cp, "connectorStyle", 3, "IntegerProperty")
        prop(cp, "showConnectorName", 2 if name else 1, "IntegerProperty")
        E.SubElement(c, "ElementFont", {"color": BLACK, "name": "Arial", "size": "12", "style": "0"})
        stroke = E.SubElement(E.SubElement(c, "Line", {"cap": "0", "color": BLACK, "transparency": "0", "weight": "0.75"}), "Stroke")
        if returning:
            stroke.set("dash", "5.0,5.0")
        lines = name.count("\n") + 1
        lw, lh = text_width(name), 15 * lines + 2
        if label is None:  # centred above the first segment
            lx = (pts[0][0] + pts[1][0]) / 2 - lw / 2
            ly = min(pts[0][1], pts[1][1]) - lh - 3
        else:
            lx, ly = label
        E.SubElement(c, "Caption", {"x": str(round(lx)), "y": str(round(ly)), "width": str(round(lw)), "height": str(lh),
                                    "visible": "true" if name else "false", "side": "None",
                                    "internalWidth": "-2147483648", "internalHeight": "-2147483648"})
        ps = E.SubElement(c, "Points")
        for x, y in pts:
            E.SubElement(ps, "Point", {"x": str(round(x)), "y": str(round(y))})
        return mid


# =====================================================================
# BC 25 - Hạ tầng lab1 (deployment): host -> OS -> Kubernetes -> groups
# =====================================================================
def bc25():
    d = Diagram("25-infra-lab1", "BC 25 - Hạ tầng lab1", "DeploymentDiagram")
    S = d.shape
    # External systems, top row
    S("Node", "ws", "Máy trạm quản trị", 10, 10, 200, 90)
    S("Artifact", "tools", "Trình duyệt, kubectl, Helm", 22, 42, 176, 46, parent="ws")
    S("Node", "github", "GitHub", 330, 10, 240, 90)
    S("Artifact", "repo-app", "K8s-Hub", 342, 42, 96, 46, parent="github")
    S("Artifact", "repo-ops", "K8s-Hub-Gitops", 448, 42, 112, 46, parent="github")
    S("Node", "ghcr", "GHCR", 586, 10, 126, 90)
    S("Artifact", "images", "Image backend,\nfrontend", 594, 40, 110, 52, parent="ghcr")
    # The host and its layers
    S("Node", "lab1", "Máy chủ lab1 · HP ProDesk 400 G4", 10, 150, 700, 515, align=0)
    S("Node", "os", "Ubuntu 26.04 LTS · containerd 2.2", 25, 180, 670, 470, parent="lab1", align=0)
    S("Node", "k8s", "Kubernetes v1.37 (kubeadm, một nút)", 40, 210, 640, 425, parent="os", align=0)
    # Namespaces grouped by role. The platform group sits bottom-left so its Rancher agent
    # can reach the Rancher server below without crossing another group.
    S("Package", "g-data", "Dữ liệu và quan sát", 55, 245, 300, 140, parent="k8s", align=0)
    S("Component", "pg", "PostgreSQL 18\n(CloudNativePG)", 67, 280, 135, 48, parent="g-data", own=True)
    S("Component", "prom", "Prometheus,\nAlertmanager", 210, 280, 135, 48, parent="g-data", own=True)
    S("Component", "lgt", "Grafana, Loki,\nTempo", 67, 333, 135, 48, parent="g-data", own=True)
    S("Component", "alloy", "Alloy + Beyla\n(eBPF)", 210, 333, 135, 48, parent="g-data", own=True)
    S("Package", "g-cicd", "Chuỗi CI/CD", 365, 245, 300, 140, parent="k8s", align=0)
    S("Component", "jenkins", "Jenkins\n(controller)", 377, 280, 110, 48, parent="g-cicd", own=True)
    S("Component", "agent", "Pod agent\n(theo build)", 540, 280, 115, 48, parent="g-cicd", own=True)
    S("Component", "argocd", "Argo CD", 450, 333, 115, 48, parent="g-cicd", own=True)
    S("Package", "g-platform", "Nền tảng cụm", 55, 425, 300, 195, parent="k8s", align=0)
    S("Component", "cp", "Control plane\n(kubeadm)", 67, 460, 135, 48, parent="g-platform", own=True)
    S("Component", "cilium", "Cilium 1.20\n(CNI, Hubble)", 210, 460, 135, 48, parent="g-platform", own=True)
    S("Component", "dns", "CoreDNS,\nmetrics-server", 67, 513, 135, 48, parent="g-platform", own=True)
    S("Component", "storage", "local-path-\nprovisioner", 210, 513, 135, 48, parent="g-platform", own=True)
    S("Component", "certm", "cert-manager", 67, 566, 135, 48, parent="g-platform", own=True)
    S("Component", "ragent", "Rancher agent,\nwebhook", 210, 566, 135, 48, parent="g-platform", own=True)
    S("Package", "g-app", "Ứng dụng K8s-Hub", 365, 425, 300, 140, parent="k8s", align=0)
    S("Component", "fe", "Frontend\n(Next.js)", 377, 460, 105, 48, parent="g-app", own=True)
    S("Component", "be", "Backend\n(FastAPI)", 540, 460, 115, 48, parent="g-app", own=True)
    S("Component", "sb", "Sandbox\n(công cụ CLI)", 377, 513, 105, 48, parent="g-app", own=True)
    # Bottom row, outside lab1. The Rancher node reaches lower than the external services, so the
    # "Powered By" line of the Community Edition lands in empty space at the bottom right.
    S("Node", "rancher", "Máy chủ Rancher (LAN)", 10, 705, 300, 110)
    S("Component", "rserver", "Rancher v2.15.2", 75, 745, 170, 48, parent="rancher")
    S("Node", "ext", "Dịch vụ bên ngoài", 365, 705, 345, 90)
    S("Component", "llm", "LLM API\n(Groq, Google)", 380, 737, 150, 48, parent="ext")
    S("Component", "langfuse", "Langfuse Cloud", 545, 737, 150, 48, parent="ext")

    L = d.link
    L("Dependency", "ws", "lab1", [(210, 55), (300, 55), (300, 150)], "HTTP qua NodePort", label=(306, 112))
    L("Dependency", "g-cicd", "github", [(450, 245), (450, 100)], "Git qua HTTPS", label=(456, 112))
    L("Dependency", "g-cicd", "ghcr", [(640, 245), (640, 100)], "đẩy image", label=(646, 112))
    L("Dependency", "jenkins", "agent", [(487, 304), (540, 304)], "tạo pod", label=(489, 286))
    L("Dependency", "argocd", "g-app", [(507, 381), (507, 425)], "đồng bộ", label=(513, 395))
    L("Dependency", "fe", "be", [(482, 484), (540, 484)], "HTTP/SSE", label=(483, 466))
    L("Dependency", "be", "sb", [(560, 508), (560, 537), (482, 537)], "exec", label=(500, 539))
    L("Dependency", "be", "ext", [(630, 508), (630, 705)], "HTTPS", label=(636, 676))
    L("Dependency", "ragent", "rancher", [(277, 614), (277, 705)], "đăng ký cụm", label=(283, 676))
    return d


# =====================================================================
# BC 26 - Tổng quan CI/CD (component): CI column -> CD column
# =====================================================================
def bc26():
    d = Diagram("26-cicd-overview", "BC 26 - Luồng tích hợp và triển khai", "ComponentDiagram")
    S = d.shape
    S("Actor", "dev", "Lập trình viên", 215, 5, 50, 55)
    S("Package", "ci", "Tích hợp liên tục (CI)", 10, 100, 270, 390, align=0)
    S("Component", "app", "Kho mã K8s-Hub\n(GitHub, nhánh main)", 40, 150, 200, 56, parent="ci", own=True)
    S("Component", "jenkins", "Jenkins\n(Multibranch Pipeline)", 40, 280, 200, 56, parent="ci", own=True)
    S("Component", "ghcr", "GHCR\n(image backend, frontend)", 40, 410, 200, 56, parent="ci", own=True)
    S("Package", "cd", "Triển khai liên tục theo GitOps (CD)", 440, 230, 270, 390, align=0)
    S("Component", "ops", "Kho K8s-Hub-Gitops\n(chart Helm, values lab1)", 470, 280, 200, 56, parent="cd", own=True)
    S("Component", "argo", "Argo CD\n(Application k8s-hub)", 470, 410, 200, 56, parent="cd", own=True)
    S("Component", "ns", "lab1: namespace k8s-hub\n(backend, frontend)", 470, 540, 200, 56, parent="cd", own=True)

    L = d.link
    L("Dependency", "dev", "app", [(240, 84), (240, 150)], "(1) merge vào main", label=(118, 126))
    L("Dependency", "app", "jenkins", [(140, 206), (140, 280)], "(2) phát hiện\ncommit mới", label=(146, 226))
    L("Dependency", "jenkins", "ghcr", [(140, 336), (140, 410)], "(3) build, đẩy\nimage <sha>", label=(146, 356))
    L("Dependency", "jenkins", "ops", [(240, 308), (470, 308)], "(4) commit\nimage.tag = <sha>", label=(300, 272))
    L("Dependency", "ops", "argo", [(570, 336), (570, 410)], "(5) phát hiện\nrevision mới", label=(576, 356))
    L("Dependency", "argo", "ns", [(570, 466), (570, 540)], "(6) đồng bộ chart,\nJob migration", label=(576, 486))
    L("Dependency", "ghcr", "ns", [(140, 466), (140, 568), (470, 568)], "(7) kubelet kéo image", label=(292, 550))
    return d


# =====================================================================
# BC 27 - Hoạt động pipeline Jenkins (activity), happy path only
# =====================================================================
def bc27():
    d = Diagram("27-activity-pipeline", "BC 27 - Hoạt động pipeline Jenkins", "ActivityDiagram")
    S = d.shape
    S("InitialNode", "start", "", 240, 10, 20, 20)
    steps = [  # key, name, y, height
        ("detect", "Phát hiện commit mới trên nhánh main", 55, 36),
        ("pod", "Tạo pod agent: python, node, hai container\nkaniko, yq, git", 116, 46),
        ("checkout", "Checkout mã nguồn tại commit đó", 187, 36),
        ("prepare", "Prepare: IMAGE_TAG = 7 ký tự đầu\ncủa mã commit", 248, 46),
    ]
    for k, n, y, h in steps:
        S("ActivityAction", k, n, 90, y, 320, h)
    S("ForkNode", "fork1", "", 40, 319, 420, 6)
    S("ActivityAction", "test-be", "Test backend:\nruff check, pytest (JUnit)", 20, 350, 220, 46)
    S("ActivityAction", "test-fe", "Test frontend:\nnpm ci, typecheck, eslint", 260, 350, 220, 46)
    S("JoinNode", "join1", "", 40, 421, 420, 6)
    S("ForkNode", "fork2", "", 40, 452, 420, 6)
    S("ActivityAction", "img-be", "Build & push backend:\nkaniko đẩy image lên GHCR", 20, 483, 220, 46)
    S("ActivityAction", "img-fe", "Build & push frontend:\nkaniko đẩy image lên GHCR", 260, 483, 220, 46)
    S("JoinNode", "join2", "", 40, 554, 420, 6)
    tail = [
        ("clone", "Deploy: clone kho K8s-Hub-Gitops", 585, 36),
        ("yq", "yq ghi image.tag vào\nenvironments/lab1/values.yaml", 646, 46),
        ("push", "Commit \"ci: deploy k8s-hub <tag> to lab1\"\nvà push lên nhánh main", 717, 46),
        ("junit", "Post: công bố kết quả kiểm thử JUnit", 788, 36),
    ]
    for k, n, y, h in tail:
        S("ActivityAction", k, n, 90, y, 320, h)
    S("ActivityFinalNode", "end", "", 239, 849, 22, 22)

    def flow(a, b, x=250):
        ya = d.items[a]["box"][1] + d.items[a]["box"][3]
        yb = d.items[b]["box"][1]
        d.link("ControlFlow", a, b, [(x, ya), (x, yb)])

    chain = ["start", "detect", "pod", "checkout", "prepare", "fork1"]
    for a, b in zip(chain, chain[1:]):
        flow(a, b)
    for left, right, src, dst in (("test-be", "test-fe", "fork1", "join1"), ("img-be", "img-fe", "fork2", "join2")):
        flow(src, left, 130)
        flow(src, right, 370)
        flow(left, dst, 130)
        flow(right, dst, 370)
    flow("join1", "fork2")
    chain = ["join2", "clone", "yq", "push", "junit", "end"]
    for a, b in zip(chain, chain[1:]):
        flow(a, b)
    return d


# =====================================================================
# BC 28 - Tuần tự triển khai một commit (sequence)
# =====================================================================
def bc28():
    d = Diagram("28-sequence-deploy", "BC 28 - Tuần tự triển khai", "InteractionDiagram")
    parts = [  # key, kind, name
        ("dev", "InteractionActor", "Lập trình viên"),
        ("app", "InteractionLifeLine", "GitHub\nK8s-Hub"),
        ("jenkins", "InteractionLifeLine", "Jenkins"),
        ("ghcr", "InteractionLifeLine", "GHCR"),
        ("ops", "InteractionLifeLine", "GitHub\nK8s-Hub-Gitops"),
        ("argo", "InteractionLifeLine", "Argo CD"),
        ("k8s", "InteractionLifeLine", "Kubernetes API\n(ns k8s-hub)"),
    ]
    X = {}
    for i, (k, kind, name) in enumerate(parts):
        cx = 55 + 100 * i
        X[k] = cx
        d.shape(kind, k, name, cx - 50, 10, 100, 670)

    def msg(a, b, y, name, ret=False, label=None):
        if a == b:
            pts = [(X[a], y), (X[a] + 35, y), (X[a] + 35, y + 15), (X[a], y + 15)]
            if label is None:
                lines = name.count("\n") + 1
                label = (X[a] + 8, y - (15 * lines + 2) - 3)
        else:
            pts = [(X[a], y), (X[b], y)]
        d.link("Message", a, b, pts, name, label=label, returning=ret)

    msg("dev", "app", 100, "merge vào main")
    msg("jenkins", "app", 150, "quét nhánh,\ncheckout")
    msg("jenkins", "jenkins", 200, "test backend,\nfrontend")
    msg("jenkins", "ghcr", 250, "đẩy image <sha>")
    msg("jenkins", "ops", 300, "commit\nimage.tag", label=(367, 266))
    msg("argo", "ops", 350, "phát hiện\nrevision mới")
    msg("argo", "k8s", 400, "PreSync: Job\nk8s-hub-migrate")
    msg("k8s", "argo", 440, "Job Succeeded", ret=True)
    msg("argo", "k8s", 490, "đồng bộ\ntài nguyên")
    msg("k8s", "ghcr", 540, "kéo image", label=(374, 521))
    msg("k8s", "argo", 580, "Pod mới Ready", ret=True)
    msg("argo", "argo", 630, "Synced,\nHealthy")
    return d


# =====================================================================
# BC 29 - Luồng dữ liệu quan sát cho RCA (component)
# sources -> Alloy (logs, events, Beyla) -> Loki / Tempo / Prometheus -> backend
# Facts: ConfigMap monitoring/alloy and Prometheus/Loki/Tempo APIs on lab1, 07/12/2026.
# =====================================================================
def bc29():
    d = Diagram("29-telemetry-flow", "BC 29 - Luồng dữ liệu quan sát cho RCA", "ComponentDiagram")
    S = d.shape
    S("Package", "src", "Nguồn dữ liệu trên lab1", 10, 10, 740, 100, align=0)
    S("Component", "pod", "Pod ứng dụng\n(stdout, stderr)", 25, 40, 150, 56, parent="src", own=True)
    S("Component", "api", "Kubernetes API\n(đối tượng Event)", 195, 40, 150, 56, parent="src", own=True)
    S("Component", "kernel", "Nhân Linux\n(lời gọi HTTP, SQL)", 385, 40, 140, 56, parent="src", own=True)
    S("Component", "exp", "kubelet, node-exporter,\nkube-state-metrics,\n/metrics của backend", 595, 40, 150, 56, parent="src", own=True)
    S("Package", "alloy", "Grafana Alloy (DaemonSet)", 10, 170, 530, 105, align=0)
    S("Component", "a-logs", "loki.source.\nkubernetes", 25, 205, 150, 56, parent="alloy", own=True)
    S("Component", "a-events", "loki.source.\nkubernetes_events", 195, 205, 150, 56, parent="alloy", own=True)
    S("Component", "beyla", "beyla.ebpf", 385, 205, 140, 56, parent="alloy", own=True)
    S("Component", "prom", "Prometheus v3.14\n(metrics,\ngiữ 30 ngày)", 610, 205, 135, 220)
    S("Component", "loki", "Loki 3.7 (logs, Event)\ngiữ 168 giờ", 25, 370, 320, 56)
    S("Component", "tempo", "Tempo 3.0\n(traces)", 385, 370, 140, 56)
    S("Package", "be", "Backend K8s-Hub", 10, 500, 740, 105, align=0)
    S("Component", "agent", "Công cụ của agent Chat\n(truy vấn theo câu hỏi)", 25, 535, 320, 56, parent="be", own=True)
    S("Component", "rca", "Pipeline RCA: detector logs,\nmetrics, traces", 385, 535, 360, 56, parent="be", own=True)

    L = d.link
    L("Dependency", "pod", "a-logs", [(100, 96), (100, 205)], "đọc log", label=(106, 133))
    L("Dependency", "api", "a-events", [(270, 96), (270, 205)], "watch Event", label=(276, 133))
    L("Dependency", "kernel", "beyla", [(455, 96), (455, 205)], "eBPF probe", label=(461, 133))
    L("Dependency", "exp", "prom", [(677, 96), (677, 205)], "scrape\n60 s", label=(683, 126))
    L("Dependency", "a-logs", "loki", [(100, 261), (100, 370)], "push HTTP", label=(106, 300))
    L("Dependency", "a-events", "loki", [(270, 261), (270, 370)], "push HTTP", label=(276, 300))
    L("Dependency", "beyla", "tempo", [(455, 261), (455, 370)], "OTLP gRPC,\nlấy mẫu 20%", label=(461, 292))
    L("Dependency", "beyla", "prom", [(525, 233), (610, 233)], "remote\nwrite", label=(548, 238))
    L("Dependency", "be", "loki", [(185, 500), (185, 426)], "LogQL", label=(191, 452))
    L("Dependency", "be", "tempo", [(455, 500), (455, 426)], "TraceQL", label=(461, 452))
    L("Dependency", "be", "prom", [(677, 500), (677, 425)], "PromQL", label=(683, 452))
    return d


built = []
for fn in (bc25, bc26, bc27, bc28, bc29):
    d = fn()
    built.append({"key": d.key, "name": d.e.get("name"), "id": d.e.get("id"),
                  "shapes": len(list(d.e.iter("Shape"))), "connectors": len(d.connectors)})
E.indent(root)
E.ElementTree(root).write(OUT / "bao-cao-ch4-native.xml", encoding="utf-8", xml_declaration=True)
print(json.dumps(built, ensure_ascii=False, indent=2))
