"""Writer for Visual Paradigm project XML, the format read by VP's ImportXML command.

Shared by build_vp_report.py (BC 01-24) and build_vp_ch4.py (BC 25-29). Every shape,
connector and label position is given by the caller; nothing is laid out automatically.
Ids are hashes of a seed and a key, so importing the same file again updates the same
elements in the project instead of adding copies.
"""
import hashlib
import unicodedata
import xml.etree.ElementTree as E

NS = "http://www.visual-paradigm.com/product/vpuml/modelexporter"
WHITE = "Cr:255,255,255,255"
BLUE = "Cr:122,207,245,255"   # VP default fill, used for lifelines, classes, use cases and tables
BLACK = "Cr:0,0,0,255"
CLEAR = "Cr:255,255,255,0"
NOTE_FILL = "Cr:255,255,255,255"
CONTAINERS = {"Node", "Package", "System"}
HEADED = {"Class", "DBTable"}  # name in a header compartment, the rest drawn by VP
HIDDEN_CAPTION = {"ForkNode", "JoinNode", "MergeNode", "InitialNode", "ActivityFinalNode",
                  "InitialPseudoState", "FinalState2"}
COMPOSITE = {"MessageEnd", "AssociationEnd", "Attribute", "Operation"}
DEFAULT_FILL = {"InteractionLifeLine": BLUE, "Class": BLUE, "UseCase": BLUE, "DBTable": BLUE,
                "Package": CLEAR, "System": CLEAR, "CombinedFragment": CLEAR, "InteractionOperand": CLEAR,
                "InitialNode": BLACK, "ActivityFinalNode": BLACK,  # VP fills the inner dot with this
                "InitialPseudoState": BLACK, "FinalState2": BLACK, "ForkNode": BLACK, "JoinNode": BLACK}


def prop(parent, name, value=None, typ="StringProperty"):
    p = E.SubElement(parent, typ, {"name": name, "displayName": name})
    if value is not None:
        p.set("value", str(value).lower() if isinstance(value, bool) else str(value))
    return p


def ref(parent, name, mid):
    E.SubElement(prop(parent, name, typ="ModelRefProperty"), "ModelRef", {"id": mid})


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
_ARIAL.update({"·": 278, "đ": 556, "Đ": 722, "«": 556, "»": 556, "→": 1000, "{": 334, "}": 334})


def text_width(s, bold=False, size=12, pad=16):
    """Width in px of the longest line, plus the padding VP keeps inside a caption."""
    def adv(ch):
        return _ARIAL.get(ch) or _ARIAL.get(unicodedata.normalize("NFD", ch)[0], 556)
    widest = max(sum(adv(c) for c in line) for line in s.split("\n"))
    return widest * size / 1000 * (1.08 if bold else 1.0) + pad


def end_label(p, q, text):
    """Box for a multiplicity at end p of the segment p-q: above a horizontal line, right of a vertical
    one, 6 px from the end so that it stays off the shape the line touches. (VP places these labels
    itself when no box is stored, sometimes inside the shape.)"""
    w, h = text_width(text, pad=6), 18
    (x, y), (qx, qy) = p, q
    if abs(qx - x) >= abs(qy - y):
        return (x + 6 if qx > x else x - 6 - w), y - h - 1, w, h
    return x + 4, (y + 4 if qy > y else y - 4 - h), w, h


class Project:
    def __init__(self, seed, doc):
        self.seed, self.doc = seed, doc
        self.root = E.Element("Project", {"xmlns": NS, "name": "K8s-Hub", "exporterVersion": "16.1", "umlVersion": "2.x"})
        self.models = E.SubElement(self.root, "Models")
        self.diagrams = E.SubElement(self.root, "Diagrams")
        self.stereotypes = {}
        self.ids = set()

    def uid(self, s):
        return hashlib.sha256((self.seed + s).encode()).hexdigest()[:16]

    def new_id(self, s):
        """The id of a new element. Two elements with one id make VP drop one of them silently
        (a shape keyed "scope" once took the id of its diagram's package and lost its flows)."""
        i = self.uid(s)
        if i in self.ids:
            raise ValueError(f"duplicate id for key {s!r}")
        self.ids.add(i)
        return i

    def model(self, kind, name, key, parent):
        a = {"id": self.new_id(key), "modelType": kind, "displayModelType": kind,
             "composite": "true" if kind in COMPOSITE else "false",
             "considerDefaultProperties": "false"}
        if name:
            a["name"] = name
        m = E.SubElement(parent, "Model", a)
        p = E.SubElement(m, "ModelProperties")
        prop(p, "modelType", kind)
        prop(p, "name", name)
        return m

    def stereotype(self, name, base="Class"):
        """A Stereotype model (one per name and base type), returned by id."""
        k = (name, base)
        if k not in self.stereotypes:
            m = self.model("Stereotype", name, f"stereotype/{base}/{name}", self.models)
            prop(m.find("ModelProperties"), "baseType", base)
            self.stereotypes[k] = m.get("id")
        return self.stereotypes[k]

    def write(self, path):
        E.indent(self.root)
        E.ElementTree(self.root).write(path, encoding="utf-8", xml_declaration=True)


class Diagram:
    def __init__(self, project, key, title, kind, diagram_id=None, doc=None):
        self.P, self.key, self.kind = project, key, kind
        self.scope = project.model("Package", title, key + "/scope", project.models)
        self.e = E.SubElement(project.diagrams, "Diagram", {
            "name": title, "id": diagram_id or project.new_id(key + "/diagram"), "diagramType": kind,
            "displayDiagramType": kind, "connectorStyle": "Oblique", "documentation": doc or project.doc,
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

    def model(self, kind, name, key, parent=None):
        return self.P.model(kind, name, self.key + "/" + key, sub(parent if parent is not None else self.scope, "ChildModels"))

    # ---- shapes -------------------------------------------------------
    def shape(self, kind, key, name, x, y, w, h, parent=None, own=False, fill=None, align=None,
              model_id=None, caption=None, props=None, font=12, z=None):
        """parent: key of the container shape. own: the container's model also owns this model.
        model_id: show an existing model of the project (no new model is written).
        caption: (x, y, w, h) in canvas coordinates, for a label placed outside the shape.
        props: extra DiagramElementProperties as {name: (value, type)}."""
        if model_id is None:
            owner = self.items[parent]["model"] if (parent and own) else self.scope
            m = self.model(kind, name, key, owner)
            mid = m.get("id")
        else:
            m, mid = None, model_id
        if z is None:
            self.z += 1
            z = self.z
        attrs = {"shapeType": kind, "name": name, "id": self.P.new_id(self.key + "/shape/" + key), "model": mid,
                 "x": str(round(x)), "y": str(round(y)), "width": str(round(w)), "height": str(round(h)),
                 "zorder": str(z)}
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
            fill = DEFAULT_FILL.get(kind, WHITE)
        prop(p, "background", fill, "ColorProperty")
        if align is None:
            align = 1 if kind in CONTAINERS else 4
        prop(p, "modelElementNameAlignment", align, "IntegerProperty")
        if kind == "InteractionLifeLine":
            prop(p, "showClassifier", False, "BooleanProperty")
        for k, (v, t) in (props or {}).items():
            prop(p, k, v, t)
        E.SubElement(s, "ElementFont", {"color": BLACK, "name": "Arial", "size": str(font), "style": "0"})
        E.SubElement(E.SubElement(s, "Line", {"color": BLACK, "weight": "0.75", "transparency": "0", "cap": "0"}), "Stroke")
        cap = {"internalWidth": "-2147483648", "internalHeight": "-2147483648"}
        if kind in ("InteractionActor", "InteractionLifeLine"):
            cap = None  # VP lays out lifeline heads itself
        elif caption is not None:
            cx, cy, cw, ch = caption
            cap.update(x=str(round(cx)), y=str(round(cy)), width=str(round(cw)), height=str(round(ch)), side="None", visible="true")
        elif kind == "Actor":  # absolute caption under the stick figure
            cw = max(w, text_width(name))
            cap.update(x=str(round(x + w / 2 - cw / 2)), y=str(round(y + h + 4)), width=str(round(cw)), height=str(16 * (name.count("\n") + 1) + 2),
                       side="None", visible="true")
        elif kind == "Artifact" and not parent:
            cap.update(x=str(round(x)), y=str(round(y + 5)), width=str(round(w - 4)), height=str(round(max(18, h - 10))), side="None", visible="true")
        elif kind in ("CombinedFragment", "InteractionOperand"):
            cap.update(x="0", y="0", width="0", height="0", side="None", visible="true")
        elif kind == "State2":
            cap.update(x=str(round(x)), y=str(round(y)), width=str(round(w - 4)), height=str(round(h)), side="None", visible="true")
        else:
            lines = name.count("\n") + 1
            if kind in CONTAINERS:
                caph = 16 * lines + 4
            elif kind in HEADED:
                caph = 18 * lines + 4
            else:
                caph = h - 2
            cap.update(x="2", y="0", width=str(round(w - 4)), height=str(round(caph)), side="FreeMove",
                       visible="false" if kind in HIDDEN_CAPTION else "true")
        if cap:
            E.SubElement(s, "Caption", cap)
        E.SubElement(s, "FillColor", {"color": fill, "style": "1", "transparency": "100" if fill.endswith(",0") else "0", "type": "1"})
        self.items[key] = {"shape": s, "model": m, "mid": mid, "box": (x, y, w, h), "kind": kind}
        return s

    def center(self, key):
        x, y, w, h = self.items[key]["box"]
        return x + w / 2, y + h / 2

    def box(self, key):
        return self.items[key]["box"]

    # ---- model content --------------------------------------------------
    def classifier(self, key, attrs=(), ops=(), stereotype=None):
        """Attributes ("name : type" or "name") and operations ("name()") of a Class shape."""
        m = self.items[key]["model"]
        mp = m.find("ModelProperties")
        if stereotype:
            E.SubElement(prop(mp, "stereotypes", typ="ModelRefsProperty"), "ModelRef", {"id": self.P.stereotype(stereotype)})
        for i, a in enumerate(attrs):
            n, _, t = a.partition(":")
            at = self.model("Attribute", n.strip(), f"{key}/attr{i}", m)
            ap = at.find("ModelProperties")
            if t.strip():
                E.SubElement(prop(ap, "type", typ="TextModelProperty"), "StringValue", {"value": t.strip()})
            prop(ap, "visibility", "public")
        for i, o in enumerate(ops):
            op = self.model("Operation", o.replace("()", "").strip(), f"{key}/op{i}", m)
            prop(op.find("ModelProperties"), "visibility", "public")

    def documentation(self, key, text):
        m = self.items[key]["model"]
        html = "<HTML><BODY>" + "".join(f'<p style="margin-top: 0">{line}</p>' for line in text.split("\n")) + "</BODY></HTML>"
        p = prop(m.find("ModelProperties"), "documentation", html, "HTMLProperty")
        p.set("plainTextValue", text)

    # ---- connectors ---------------------------------------------------
    def link(self, kind, a, b, pts, name="", label=None, returning=False, ends=None, guard=None,
             model_id=None, show_name=None, dashed=False, props=None):
        """pts: absolute polyline. label: (x, y) top-left of the caption, or None for the default.
        ends: for an Association, ((multiplicity, aggregation), (multiplicity, aggregation)) of the
        from and to ends. guard: guard text of a ControlFlow or Transition2 (drawn in brackets).
        model_id: draw an existing relationship of the project (no new model is written)."""
        self.nlinks += 1
        key = f"link{self.nlinks}"
        A, B = self.items[a], self.items[b]
        am, bm = A["mid"], B["mid"]
        if model_id is None:
            m = self.model(kind, name, key)
            mid = m.get("id")
            p = m.find("ModelProperties")
            if kind in ("Message", "Association"):
                ref(p, "endRelationshipFromMetaModelElement", am)
                ref(p, "endRelationshipToMetaModelElement", bm)
                end_kind = "MessageEnd" if kind == "Message" else "AssociationEnd"
                for i, (side, target) in enumerate((("FromEnd", am), ("ToEnd", bm))):
                    em = self.P.model(end_kind, "", self.key + "/" + key + "/" + side, E.SubElement(m, side))
                    ep = em.find("ModelProperties")
                    ref(ep, "EndModelElement", target)
                    if kind == "Association":
                        mult, agg = (ends or (("", "None"), ("", "None")))[i]
                        prop(ep, "multiplicity", mult or "Unspecified")
                        prop(ep, "navigable", "Unspecified")
                        prop(ep, "aggregationKind", agg)
                if kind == "Message":
                    self.nmsg += 1
                    prop(p, "type", "Message")
                    prop(p, "asynchronous", False, "BooleanProperty")
                    if returning:
                        self.P.model("ActionTypeReturn", "", self.key + "/" + key + "/return", prop(p, "actionType", typ="ModelProperty"))
                    prop(p, "sequenceNumber", str(self.nmsg))
                cat = "End"
            else:
                ref(p, "from", am)
                ref(p, "to", bm)
                if guard:
                    if kind == "Transition2":
                        g = self.P.model("Constraint", "", self.key + "/" + key + "/guard", prop(p, "guard", typ="ModelProperty"))
                        prop(g.find("ModelProperties"), "specification", guard)
                    else:
                        prop(p, "guard", guard)
                cat = "Simple"
            for target, direction in ((A["model"], "From"), (B["model"], "To")):
                if target is not None:
                    E.SubElement(sub(target, direction + cat + "Relationships"), "RelationshipRef", {"id": mid, "from": am, "to": bm})
        else:
            mid = model_id
        xs = [q[0] for q in pts]
        ys = [q[1] for q in pts]
        c = E.SubElement(self.connectors, "Connector", {
            "shapeType": kind, "connectorStyle": "Follow Diagram",
            "from": A["shape"].get("id"), "to": B["shape"].get("id"), "name": name,
            "id": self.P.new_id(self.key + "/connector/" + key), "model": mid,
            "x": str(round(min(xs))), "y": str(round(min(ys))),
            "width": str(max(1, round(max(xs) - min(xs)))), "height": str(max(1, round(max(ys) - min(ys)))), "zorder": "500"})
        cp = E.SubElement(c, "DiagramElementProperties")
        ref(cp, "metaModelElement", mid)
        for k in ("x", "y", "width", "height"):
            prop(cp, k, c.get(k), "IntegerProperty")
        prop(cp, "connectorStyle", 3, "IntegerProperty")
        shown = bool(name or guard) if show_name is None else show_name
        prop(cp, "showConnectorName", 2 if shown else 1, "IntegerProperty")
        if kind == "Association" and ends:  # A is the "from" end, B the "to" end
            for side, (p, q), (mult, _) in (("A", (pts[0], pts[1]), ends[0]), ("B", (pts[-1], pts[-2]), ends[1])):
                if mult:
                    x, y, w, h = end_label(p, q, mult)
                    prop(cp, f"hasMultiplicity{side}Shape", True, "BooleanProperty")
                    prop(cp, f"multiplicity{side}Rectangle", f"Re:{x:.1f},{y:.1f},{w:.1f},{h:.1f}", "RectangleProperty")
        for k, (v, t) in (props or {}).items():
            prop(cp, k, v, t)
        E.SubElement(c, "ElementFont", {"color": BLACK, "name": "Arial", "size": "12", "style": "0"})
        stroke = E.SubElement(E.SubElement(c, "Line", {"cap": "0", "color": BLACK, "transparency": "0", "weight": "0.75"}), "Stroke")
        if returning or dashed:
            stroke.set("dash", "5.0,5.0")
        text = name or (f"[{guard}]" if guard else "")
        lines = text.count("\n") + 1
        lw, lh = text_width(text), 15 * lines + 2
        if label is None:  # centred above the first segment
            lx = (pts[0][0] + pts[1][0]) / 2 - lw / 2
            ly = min(pts[0][1], pts[1][1]) - lh - 3
        else:
            lx, ly = label
        E.SubElement(c, "Caption", {"x": str(round(lx)), "y": str(round(ly)), "width": str(round(lw)), "height": str(lh),
                                    "visible": "true" if shown else "false", "side": "None",
                                    "internalWidth": "-2147483648", "internalHeight": "-2147483648"})
        ps = E.SubElement(c, "Points")
        for x, y in pts:
            E.SubElement(ps, "Point", {"x": str(round(x)), "y": str(round(y))})
        return mid
