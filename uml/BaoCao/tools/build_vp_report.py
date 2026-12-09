"""Build native, editable Visual Paradigm XML for the report diagrams BC 01-24 (Chapters 1-3).

Every shape, connector and label position is authored here; nothing is converted from
PlantUML (the old sources in ../PlantUML are kept read-only for reference). The ERDs show
the physical tables of tools/reference-project.xml, the model the project was started
from: they are drawn, not copied, so the tables keep every column and constraint.

  python build_vp_report.py      # writes ../bao-cao-native.xml, ../diagram-index.json, ../diagram-list.txt

Content checked against the application at b9d406d (build #6, 06/12/2026).
"""
from pathlib import Path
import json
import sys
import xml.etree.ElementTree as E

sys.path.insert(0, str(Path(__file__).resolve().parent))
from vpxml import Project, Diagram, prop, text_width, WHITE  # noqa: E402

sys.stdout.reconfigure(encoding="utf-8")
HERE = Path(__file__).resolve().parent
OUT = HERE.parent  # uml/BaoCao
SEED = "k8shub-report-20261208:"
DOC = "Báo cáo K8s-Hub, chương 1-3; đối chiếu mã nguồn b9d406d (build Jenkins #6, 06/12/2026)."
P = Project(SEED, DOC)


# ---------------------------------------------------------------------------
# Physical tables of the reference model (used by the ERDs)
# ---------------------------------------------------------------------------
def _load(path):
    r = E.parse(path).getroot()
    for e in r.iter():
        e.tag = e.tag.split("}")[-1]
    return r


_ref = _load(HERE / "reference-project.xml")
TABLES = {}  # name -> {"id", "cols": [(name, shown type, primary key)]}
for _m in _ref.iter("Model"):
    if _m.get("modelType") != "DBTable":
        continue
    cols = []
    for c in _m.iter("Model"):
        if c.get("modelType") != "DBColumn":
            continue
        cp = c.find("ModelProperties")
        val = {p.get("name"): p.get("value") for p in cp}
        typ = val.get("type") or ""
        user = cp.find("./ModelsProperty[@name='userTypes']/Model/ModelProperties/StringProperty[@name='type']")
        if user is not None and user.get("value"):  # PostgreSQL type, drawn instead (see table())
            typ = user.get("value")
        if val.get("length") not in (None, "", "0"):
            typ += f"({val['length']})"
        cols.append((c.get("name"), typ, val.get("primaryKey") == "true"))
    TABLES[_m.get("name")] = {"id": _m.get("id"), "cols": cols}
FKS = {}  # (child table, column) -> (model id, parent table)
for _m in _ref.iter("Model"):
    if _m.get("modelType") != "DBForeignKey":
        continue
    _p = _m.find("ModelProperties")
    _parent = next(t for t, v in TABLES.items() if v["id"] == _p.find("./ModelRefProperty[@name='from']/ModelRef").get("id"))
    _child = next(t for t, v in TABLES.items() if v["id"] == _p.find("./ModelRefProperty[@name='to']/ModelRef").get("id"))
    _col = _m.get("name")[len(f"fk_{_child}_"):-len(f"_{_parent}")]
    FKS[(_child, _col)] = (_m.get("id"), _parent)

ROW, HEAD = 18, 24  # DB table row height and header height drawn by VP (Arial 12)


def table_size(name, mode="all"):
    cols = TABLES[name]["cols"]
    if mode == "keys":
        keyed = {c for (t, c) in FKS if t == name}
        cols = [c for c in cols if c[2] or c[0] in keyed]
    wname = max(text_width(n, bold=pk, pad=0) for n, _, pk in cols)
    wtype = max(text_width(t, bold=pk, pad=0) for _, t, pk in cols)
    w = max(24 + wname + 22 + wtype + 30, text_width(name, bold=True) + 20)
    return round(w), HEAD + ROW * len(cols) + 6


def table(d, name, x, y, mode="all", key=None):
    w, h = table_size(name, mode)
    d.shape("DBTable", key or name, name, x, y, w, h, model_id=TABLES[name]["id"],
            props={"showColumnsMode": (1 if mode == "all" else 5, "IntegerProperty")})
    dp = d.e.find("DiagramProperties")
    if dp.find("BooleanProperty[@name='_showColumnUserType']") is None:
        # Draw the PostgreSQL type of each column (jsonb, timestamptz, UUID) instead of the generic one.
        prop(dp, "_showColumnUserType", True, "BooleanProperty")
    return x, y, w, h


def fk(d, child, col, pts, parent_key=None, child_key=None):
    mid, parent = FKS[(child, col)]
    d.link("DBForeignKey", parent_key or parent, child_key or child, pts, model_id=mid)


# ---------------------------------------------------------------------------
# Small helpers shared by the diagrams
# ---------------------------------------------------------------------------
def note(d, key, x, y, text, anchor=None, pts=None, w=None):
    lines = text.split("\n")
    w = w or round(text_width(text) + 14)
    d.shape("NOTE", key, "", x, y, w, 16 * len(lines) + 16)
    d.documentation(key, text)
    if anchor:
        d.link("Anchor", key, anchor, pts, dashed=True)


def cls(d, key, name, x, y, attrs=(), ops=(), stereo=None, w=None):
    """A Class shape sized to its compartments (VP draws 14 px per member)."""
    texts = [name] + [a.replace(":", " : ") for a in attrs] + [o for o in ops]
    w = w or round(max(text_width(t, bold=(t == name)) for t in texts) + 12)
    h = 22 + (14 if stereo else 0) + 14 * max(1, len(attrs)) + 8 + (14 * len(ops) + 8 if ops else 0)
    # Without requestResetCaptionSize VP keeps a 14 px header caption and cuts the name under the stereotype.
    d.shape("Class", key, name, x, y, w, h, props={"visibilityStyle": (2, "IntegerProperty"),
                                                   "requestResetCaptionSize": (True, "BooleanProperty")})
    d.classifier(key, [a.replace(":", " :", 1) if ":" in a else a for a in attrs], ops, stereotype=stereo)
    return x, y, w, h


def pt(d, key, side, at=None):
    """A point on the edge of a shape: side t, b, l or r; at is the absolute x (t, b) or y (l, r),
    the middle of the edge by default. Connectors start and end on edges, never inside a box."""
    x, y, w, h = d.box(key)
    if side in ("t", "b"):
        return (x + w / 2 if at is None else at, y if side == "t" else y + h)
    return (x if side == "l" else x + w, y + h / 2 if at is None else at)


def action(d, key, name, cx, y, w=None, h=None):
    lines = name.count("\n") + 1
    w = w or round(max(160, text_width(name) + 24))
    h = h or (16 * lines + 14)
    d.shape("ActivityAction", key, name, cx - w / 2, y, w, h)
    return cx - w / 2, y, w, h


def bottom(d, key):
    x, y, w, h = d.box(key)
    return y + h


# Sequence diagrams ---------------------------------------------------------
class Seq:
    def __init__(self, key, title, parts, length, top=10):
        """parts: [(key, kind, name, centre x, head width)]"""
        self.d = Diagram(P, key, title, "InteractionDiagram")
        self.X = {}
        for k, kind, name, cx, w in parts:
            self.X[k] = cx
            self.d.shape(kind, k, name, cx - w / 2, top, w, length)

    def msg(self, a, b, y, name, ret=False, label=None):
        X = self.X
        if a == b:
            pts = [(X[a], y), (X[a] + 35, y), (X[a] + 35, y + 15), (X[a], y + 15)]
            if label is None:
                lines = name.count("\n") + 1
                label = (X[a] + 8, y - (15 * lines + 2) - 3)
        else:
            pts = [(X[a], y), (X[b], y)]
        return self.d.link("Message", a, b, pts, name, label=label, returning=ret)

    def frag(self, key, operator, x0, x1, operands, covered):
        """operands: [(top, bottom, guard, [message ids])]; the first top and last bottom bound the fragment.
        VP writes each guard at (left + 38, operand top + 21..36): keep the first message lower."""
        d = self.d
        y0, y1 = operands[0][0], operands[-1][1]
        d.shape("CombinedFragment", key, f"{operator} {operands[0][2]}", x0, y0, x1 - x0, y1 - y0, z=1)
        m = d.items[key]["model"]
        mp = m.find("ModelProperties")
        prop(mp, "interactionOperator", operator)
        rp = prop(mp, "coveredLifeLines", typ="ModelRefsProperty")
        for k in covered:
            E.SubElement(rp, "ModelRef", {"id": d.items[k]["mid"]})
        for i, (ya, yb, guard, msgs) in enumerate(operands):
            o = d.model("InteractionOperand", f"Operand {i + 1}", f"{key}/op{i}", m)
            op = o.find("ModelProperties")
            refs = prop(op, "messages", typ="ModelRefsProperty")
            for mid in msgs:
                E.SubElement(refs, "ModelRef", {"id": mid})
            g = P.model("InteractionConstraint", "", f"{d.key}/{key}/guard{i}", prop(op, "guard", typ="ModelProperty"))
            prop(g.find("ModelProperties"), "constraint", guard)
            d.shape("InteractionOperand", f"{key}/o{i}", "", x0, ya, x1 - x0, yb - ya, parent=key,
                    model_id=o.get("id"), z=2)


# ===========================================================================
# BC 01 - Use case tổng quát
# ===========================================================================
def bc01():
    d = Diagram(P, "01-use-case", "BC 01 - Use case tổng quát", "UseCaseDiagram")
    S = d.shape
    order = [("c1", "UC-01\nXác thực và tài khoản"), ("c2", "UC-02\nTra cứu bằng hội thoại"),
             ("c3", "UC-03\nĐề xuất thay đổi"), ("c7", "UC-07\nĐề xuất hoàn tác"),
             ("c5", "UC-05\nChẩn đoán RCA"), ("c6", "UC-06\nTiếp tục từ chẩn đoán"),
             ("c8", "UC-08\nĐọc kỹ năng / công cụ"), ("c4", "UC-04\nQuyết định thay đổi"),
             ("c9", "UC-09\nQuản lý Skills / Tools"), ("c10", "UC-10\nQuản trị hệ thống")]
    top, y = {}, 45
    for k, _ in order:
        y += 34 if k in ("c7", "c6") else 0  # room for the «include» / «extend» arrow above these two
        top[k] = y
        y += 57
    S("System", "sys", "K8s-Hub", 190, 10, 330, top["c10"] + 46 + 25 - 10)
    Y = {}
    for k, n in order:
        Y[k] = top[k] + 23
        S("UseCase", k, n, 255, top[k], 200, 46, parent="sys")
    S("Actor", "u", "Người dùng", 50, Y["c5"] - 70, 30, 55)
    S("Actor", "e", "Kỹ sư", 50, (Y["c4"] + Y["c9"]) / 2 - 27, 30, 55)
    S("Actor", "a", "Quản trị viên", 50, Y["c10"] + 10, 30, 55)
    S("Actor", "am", "Alertmanager", 600, Y["c5"] - 27, 30, 55)
    L = d.link
    for k in ("c1", "c2", "c3", "c7", "c5", "c6", "c8"):
        L("Association", "u", k, [pt(d, "u", "r"), pt(d, k, "l")])
    for k in ("c4", "c9"):
        L("Association", "e", k, [pt(d, "e", "r"), pt(d, k, "l")])
    L("Association", "a", "c10", [pt(d, "a", "r"), pt(d, "c10", "l")])
    L("Association", "am", "c5", [pt(d, "am", "l"), pt(d, "c5", "r")])
    # Generalization: VP draws the triangle at the "from" end, the more general actor. The line
    # leaves the general actor under its caption (18 px).
    L("Generalization", "u", "e", [(65, bottom(d, "u") + 22), pt(d, "e", "t", 65)])
    L("Generalization", "e", "a", [(65, bottom(d, "e") + 22), pt(d, "a", "t", 65)])
    # Include: arrow at the "to" end (the included use case). Extend: arrow at the "from" end (the base).
    L("Include", "c7", "c3", [pt(d, "c7", "t"), pt(d, "c3", "b")], "«include»", label=(362, bottom(d, "c3") + 8),
      dashed=True)
    L("Extend", "c5", "c6", [pt(d, "c5", "b"), pt(d, "c6", "t")], "«extend»", label=(362, bottom(d, "c5") + 8),
      dashed=True)
    return d


# ===========================================================================
# BC 02 - Lớp phân tích
# ===========================================================================
def bc02():
    d = Diagram(P, "02-domain", "BC 02 - Lớp phân tích", "ClassDiagram")
    W, X = 160, (20, 270, 520)  # 90 px between columns: room for a name under the line, multiplicities above
    cls(d, "u", "Người dùng", X[1], 10, ["định danh", "vai trò", "trạng thái hoạt động"], w=W)
    cls(d, "r", "Lần chẩn đoán", X[0], 180, ["phạm vi / thời gian", "đồ thị / cảnh báo", "trạng thái báo cáo"], w=W)
    cls(d, "t", "Hội thoại", X[1], 180, ["tiêu đề", "ngữ cảnh"], w=W)
    cls(d, "m", "Tin nhắn", X[2], 180, ["vai trò", "nội dung", "trạng thái"], w=W)
    cls(d, "h", "Giả thuyết", X[0], 380, ["thứ hạng / điểm", "chuỗi giải thích", "phản hồi"], w=W)
    cls(d, "a", "Đề xuất thay đổi", X[1], 380, ["kế hoạch / bản diff", "thời hạn / quyết định", "kết quả / xác minh"], w=W)
    cls(d, "tc", "Lần gọi công cụ", X[2], 380, ["tên công cụ", "đầu vào / đầu ra"], w=W)
    note(d, "n", 20, 20, "RCA do hệ thống tạo\ncó thể không gắn tài khoản.", anchor="r",
         pts=[(50, 68), pt(d, "r", "t", 50)])
    A = d.link
    one, many, opt = ("1", "None"), ("0..*", "None"), ("0..1", "None")
    whole = ("1", "Composited")
    tb = bottom(d, "t")
    A("Association", "u", "r", [pt(d, "u", "b", X[1] + 25), (X[1] + 25, 130), (X[0] + 120, 130), pt(d, "r", "t", X[0] + 120)],
      "yêu cầu", ends=(opt, many), label=(X[0] + 160, 133))
    A("Association", "u", "t", [pt(d, "u", "b", X[1] + 100), pt(d, "t", "t", X[1] + 100)], "sở hữu", ends=(one, many),
      label=(X[1] + 106, 130))
    A("Association", "r", "t", [pt(d, "r", "r", 205), pt(d, "t", "l", 205)], "ngữ cảnh", ends=(opt, many),
      label=(X[0] + W + 12, 209))
    A("Association", "t", "m", [pt(d, "t", "r", 205), pt(d, "m", "l", 205)], "", ends=(whole, many))
    A("Association", "m", "tc", [pt(d, "m", "b"), pt(d, "tc", "t")], "", ends=(whole, many))
    A("Association", "r", "h", [pt(d, "r", "b", X[0] + 50), pt(d, "h", "t", X[0] + 50)], "", ends=(whole, many))
    A("Association", "t", "a", [pt(d, "t", "b", X[1] + 100), pt(d, "a", "t", X[1] + 100)], "phát sinh", ends=(opt, many),
      label=(X[1] + 106, (tb + 380) / 2 - 8))
    A("Association", "tc", "a", [pt(d, "tc", "l", 415), pt(d, "a", "r", 415)], "dẫn tới", ends=(many, opt),
      label=(X[1] + W + 20, 419))
    A("Association", "r", "a", [pt(d, "r", "b", X[0] + 120), (X[0] + 120, 330), (X[1] + 30, 330), pt(d, "a", "t", X[1] + 30)],
      "bản sửa", ends=(many, opt), label=(X[0] + 160, 333))
    ab = bottom(d, "a")
    A("Association", "a", "a", [(X[1] + 40, ab), (X[1] + 40, ab + 30), (X[1] + 120, ab + 30), (X[1] + 120, ab)],
      "hoàn tác của", ends=(many, opt), label=(X[1] + 47, ab + 33))
    return d


# ===========================================================================
# BC 03 - Kiến trúc thành phần
# ===========================================================================
def bc03():
    d = Diagram(P, "03-component", "BC 03 - Kiến trúc thành phần", "ComponentDiagram")
    S = d.shape
    S("Actor", "u", "Người vận hành", 325, 5, 30, 50)
    S("Component", "ui", "Frontend Next.js\n+ route proxy", 250, 100, 180, 46)
    S("Package", "be", "Backend FastAPI (một tiến trình)", 20, 190, 640, 320, align=0)
    S("Component", "api", "API / phân quyền", 265, 225, 150, 40, parent="be", own=True)
    S("Component", "chat", "Chat / Agent", 55, 320, 150, 40, parent="be", own=True)
    S("Component", "appr", "Approval Service", 265, 320, 150, 40, parent="be", own=True)
    S("Component", "rca", "RCA / Scanner", 475, 320, 150, 40, parent="be", own=True)
    S("Component", "tools", "Skills / Tools", 55, 435, 150, 40, parent="be", own=True)
    S("Component", "integ", "Tầng tích hợp\nvà Sandbox", 265, 430, 150, 50, parent="be", own=True)
    S("Component", "db", "PostgreSQL", 500, 560, 140, 40)
    S("Component", "ext", "Hệ thống bên ngoài\nKubernetes / telemetry\nLLM / MCP", 250, 550, 180, 62)
    L = d.link
    L("Dependency", "u", "ui", [(340, 80), (340, 100)])
    L("Dependency", "ui", "api", [(340, 146), (340, 225)], "HTTP / SSE", label=(346, 165))
    L("Dependency", "api", "chat", [(320, 265), (320, 290), (130, 290), (130, 320)])
    L("Dependency", "api", "appr", [(340, 265), (340, 320)])
    L("Dependency", "api", "rca", [(360, 265), (360, 290), (550, 290), (550, 320)])
    L("Dependency", "api", "tools", [(265, 245), (40, 245), (40, 455), (55, 455)])
    L("Dependency", "chat", "tools", [(130, 360), (130, 435)], "công cụ", label=(136, 385))
    L("Dependency", "chat", "appr", [(205, 340), (265, 340)], "đề xuất", label=(206, 322))
    L("Dependency", "rca", "appr", [(475, 340), (415, 340)], "bản sửa", label=(414, 322))
    L("Dependency", "tools", "integ", [(205, 455), (265, 455)])
    L("Dependency", "appr", "integ", [(340, 360), (340, 430)])
    L("Dependency", "rca", "integ", [(550, 360), (550, 455), (415, 455)])
    L("Dependency", "integ", "ext", [(340, 480), (340, 550)])
    L("Dependency", "be", "db", [(570, 510), (570, 560)], "SQLAlchemy", label=(576, 525))
    return d


# ===========================================================================
# BC 04 - Lớp Chat
# ===========================================================================
def bc04():
    d = Diagram(P, "04-class-chat", "BC 04 - Lớp Chat", "ClassDiagram")
    cls(d, "api", "chat.py", 20, 10, [], ["stream_reply()"], stereo="module", w=170)
    cls(d, "agent", "agent.py", 260, 10, [], ["build_chat_graph()", "history_to_messages()"], stereo="module", w=190)
    cls(d, "state", "ChatState", 520, 10, ["messages: list[AnyMessage]"], stereo="TypedDict")
    cls(d, "thread", "ChatThread", 20, 230, ["id: UUID", "user_id: UUID", "title: str", "cluster: str?", "rca_run_id: UUID?"], w=170)
    cls(d, "msg", "Message", 260, 230, ["id: UUID", "thread_id: UUID", "role: str", "content: text", "position: int", "status: str"], w=190)
    cls(d, "tc", "ToolCall", 520, 230, ["id: UUID", "message_id: UUID", "call_id: str", "name: str", "args: JSONB",
                                         "result: JSONB?", "approval_id: UUID?"])
    note(d, "n", 260, 135, "Hàm nằm trong mô-đun Python;\nkhông tạo lớp dịch vụ giả định.", anchor="agent",
         pts=[(355, 135), pt(d, "agent", "b", 355)])
    L = d.link
    L("Dependency", "api", "thread", [pt(d, "api", "b", 105), pt(d, "thread", "t", 105)], "kiểm quyền / lưu", label=(111, 150))
    L("Dependency", "api", "agent", [(190, 50), (260, 50)], "mở luồng\nagent", label=(196, 14))
    L("Dependency", "agent", "state", [(450, 50), (520, 50)], "trạng thái\nmỗi lượt", label=(452, 14))
    whole, many = ("1", "Composited"), ("0..*", "None")
    L("Association", "thread", "msg", [(190, 280), (260, 280)], ends=(whole, many))
    L("Association", "msg", "tc", [(450, 280), (520, 280)], ends=(whole, many))
    return d


# ===========================================================================
# BC 05 - Lớp phê duyệt
# ===========================================================================
def bc05():
    d = Diagram(P, "05-class-approval", "BC 05 - Lớp phê duyệt", "ClassDiagram")
    cls(d, "svc", "approval_service.py", 250, 10, [], ["propose()", "approve()", "reject()", "propose_revert()", "reverify()"],
        stereo="module", w=190)
    cls(d, "appr", "Approval", 50, 230, ["id: UUID", "status: str", "plan: JSONB", "expires_at: datetime",
                                         "before_state: JSONB?", "verify_ok: bool?", "reverts_id: UUID?"], w=190)
    cls(d, "x", "executor.py", 300, 230, [], ["snapshot()", "execute()", "record_after()"], stereo="module", w=150)
    cls(d, "v", "verifier.py", 500, 230, [], ["verify()"], stereo="module", w=150)
    cls(d, "plan", "ActionPlan", 50, 480, ["kind: str", "title: str", "danger: str", "ops: list[K8sOp]", "argv: list[str]?",
                                           "mcp: dict?", "verify: dict?"], ["to_json()", "from_json()"], stereo="dataType", w=190)
    cls(d, "op", "K8sOp", 420, 480, ["method: str", "path: str", "namespace: str?", "body: Any", "query: list",
                                     "read_path: str?"], stereo="dataType", w=180)
    L = d.link
    L("Dependency", "svc", "appr", [pt(d, "svc", "l", 90), (145, 90), pt(d, "appr", "t", 145)], "quản lý vòng đời",
      label=(150, 70))
    sb = bottom(d, "svc")
    L("Dependency", "svc", "x", [pt(d, "svc", "b", 375), pt(d, "x", "t", 375)], "thực thi\nkế hoạch lưu",
      label=(381, (sb + 230) / 2 - 16))
    L("Dependency", "svc", "v", [pt(d, "svc", "r", 90), (575, 90), pt(d, "v", "t", 575)], "xác minh riêng", label=(460, 70))
    L("Dependency", "appr", "plan", [pt(d, "appr", "b", 200), pt(d, "plan", "t", 200)], "plan lưu dạng JSONB",
      label=(206, (bottom(d, "appr") + 480) / 2 - 8))
    L("Dependency", "x", "plan", [pt(d, "x", "b", 375), (375, 530), pt(d, "plan", "r", 530)])
    L("Association", "plan", "op", [pt(d, "plan", "r", 590), pt(d, "op", "l", 590)],
      ends=(("1", "Composited"), ("0..*", "None")))
    ax, ay, aw, ah = d.box("appr")
    L("Association", "appr", "appr", [(ax + 30, ay + ah), (ax + 30, ay + ah + 32), (ax + 100, ay + ah + 32), (ax + 100, ay + ah)],
      "reverts_id", ends=(("0..*", "None"), ("0..1", "None")), label=(ax + 37, ay + ah + 35))
    return d


# ===========================================================================
# BC 06 - Lớp RCA
# ===========================================================================
def bc06():
    d = Diagram(P, "06-class-rca", "BC 06 - Lớp RCA", "ClassDiagram")
    cls(d, "entity", "Entity", 20, 10, ["kind: str", "namespace: str?", "name: str", "sub: str", "key: str"], stereo="dataType", w=170)
    cls(d, "event", "Event", 270, 10, ["id: str", "type: str", "start: datetime", "severity: str", "attrs: dict", "prior: float"], w=170)
    cls(d, "ev", "Evidence", 520, 10, ["id: str", "source: str", "text: str", "at: datetime?"], w=170)
    cls(d, "hyp", "Hypothesis", 20, 250, ["rank: int", "event_id: str", "score: float", "chain: list[str]", "rules: list[str]"], w=170)
    cls(d, "graph", "CausalGraph", 270, 250, ["events: dict[str,Event]", "edges: list[CausalEdge]", "seeds: list[str]",
                                              "truncated: bool"], ["causes_of()", "effects_of()"], w=200)
    cls(d, "edge", "CausalEdge", 540, 250, ["cause: str", "effect: str", "rule: str", "weight: float", "why: str"], w=150)
    cls(d, "rh", "RcaHypothesis", 20, 470, ["run_id: UUID", "rank: int", "event_id: str", "score: float", "feedback: str?"],
        stereo="ORM", w=170)
    cls(d, "run", "RcaRun", 290, 470, ["id: UUID", "graph: JSONB", "status: str", "report_status: str"], stereo="ORM", w=170)
    L = d.link
    L("Association", "event", "entity", [(270, 70), (190, 70)], ends=(("0..*", "None"), ("1", "None")))
    L("Association", "event", "ev", [(440, 70), (520, 70)], ends=(("1", "Composited"), ("0..*", "None")))
    L("Association", "graph", "event", [pt(d, "graph", "t", 355), pt(d, "event", "b", 355)], ends=(("1", "Shared"), ("0..*", "None")))
    L("Association", "graph", "edge", [(470, 300), (540, 300)], ends=(("1", "Composited"), ("0..*", "None")))
    L("Dependency", "hyp", "event", [pt(d, "hyp", "t", 105), (105, 190), (300, 190), pt(d, "event", "b", 300)], "event_id / chain", label=(108, 170))
    L("Dependency", "graph", "run", [pt(d, "graph", "b", 375), pt(d, "run", "t", 375)], "tuần tự hóa vào graph", label=(381, 412))
    L("Dependency", "hyp", "rh", [pt(d, "hyp", "b", 105), pt(d, "rh", "t", 105)], "ánh xạ khi lưu", label=(111, 402))
    L("Association", "run", "rh", [(290, 520), (190, 520)], ends=(("1", "Composited"), ("0..*", "None")))
    return d


# ===========================================================================
# Activity diagrams: shared drawing of decisions
# ===========================================================================
def decision(d, key, cx, cy, question=None, qbox=None):
    """A 30 px diamond; the question is written beside it at qbox (x, y, w, h)."""
    if question:
        lines = question.count("\n") + 1
        w = text_width(question) + 4
        qx, qy = qbox if qbox and len(qbox) == 2 else (cx + 20, cy - 8 * lines - 2)
        d.shape("DecisionNode", key, question, cx - 15, cy - 15, 30, 30, caption=(qx, qy, w, 16 * lines + 4))
    else:
        d.shape("MergeNode", key, "", cx - 15, cy - 15, 30, 30)


def flow(d, a, b, pts, guard=None, label=None):
    d.link("ControlFlow", a, b, pts, guard=guard, label=label)


# ===========================================================================
# BC 07 - Hoạt động Chat
# ===========================================================================
def bc07():
    d = Diagram(P, "07-activity-chat", "BC 07 - Hoạt động Chat", "ActivityDiagram")
    C = 300
    d.shape("InitialNode", "start", "", C - 10, 10, 20, 20)
    action(d, "recv", "Nhận câu hỏi và token", C, 48)
    decision(d, "ok", C, 115, "Có quyền truy cập\nvà đầu vào hợp lệ?", qbox=(C - 160, 97))
    action(d, "save", "Ghi câu hỏi + assistant chờ;\ncommit trước streaming", C, 155)
    action(d, "err", "Trả lỗi HTTP", 540, 98, w=130)
    d.shape("ActivityFinalNode", "end1", "", 529, 160, 22, 22)
    action(d, "sse", "Mở SSE và dựng agent", C, 223)
    decision(d, "loop", C, 290)
    decision(d, "more", C, 340, "Cần tiếp tục và\ncòn ngân sách?", qbox=(C - 135, 322))
    action(d, "llm", "Gọi LLM với lịch sử\nvà tập công cụ được phép", C, 380)
    decision(d, "tool", C, 460, "Có tool call?", qbox=(C + 20, 440))
    action(d, "guard", "Kiểm tra guard;\ngọi công cụ đọc hoặc đề xuất", 160, 500, w=220)
    action(d, "norm", "Chuẩn hóa đầu ra;\nđưa ToolMessage về agent", 160, 564, w=220)
    action(d, "prog", "Phát sự kiện tiến độ công cụ", 160, 628, w=220)
    action(d, "text", "Phát nội dung trả lời;\nkết thúc khi có nội dung cuối", 440, 500, w=220)
    decision(d, "join", C, 695)
    action(d, "persist", "Cố gắng lưu kết quả đã thu được\nbằng phiên cơ sở dữ liệu riêng", C, 760, w=260)
    action(d, "close", "Kết thúc stream", C, 824)
    d.shape("ActivityFinalNode", "end", "", C - 11, 878, 22, 22)
    flow(d, "start", "recv", [(C, 30), (C, 48)])
    flow(d, "recv", "ok", [(C, bottom(d, "recv")), (C, 100)])
    flow(d, "ok", "save", [(C, 130), (C, 155)], "Có", label=(C + 6, 132))
    flow(d, "ok", "err", [(C + 15, 115), pt(d, "err", "l", 115)], "Không", label=(C + 40, 96))
    flow(d, "err", "end1", [(540, bottom(d, "err")), (540, 160)])
    flow(d, "save", "sse", [(C, bottom(d, "save")), (C, 223)])
    flow(d, "sse", "loop", [(C, bottom(d, "sse")), (C, 275)])
    flow(d, "loop", "more", [(C, 305), (C, 325)])
    flow(d, "more", "llm", [(C, 355), (C, 380)], "Có", label=(C + 6, 357))
    flow(d, "more", "persist", [(C + 15, 340), (620, 340), (620, 783), (C + 130, 783)], "Không", label=(C + 40, 321))
    flow(d, "llm", "tool", [(C, bottom(d, "llm")), (C, 445)])
    flow(d, "tool", "guard", [(C - 15, 460), (160, 460), (160, 500)], "Có", label=(200, 440))
    flow(d, "tool", "text", [(C + 15, 460), (440, 460), (440, 500)], "Không", label=(445, 470))
    flow(d, "guard", "norm", [(160, bottom(d, "guard")), (160, 564)])
    flow(d, "norm", "prog", [(160, bottom(d, "norm")), (160, 628)])
    flow(d, "prog", "join", [(160, bottom(d, "prog")), (160, 695), (C - 15, 695)])
    flow(d, "text", "join", [(440, bottom(d, "text")), (440, 695), (C + 15, 695)])
    flow(d, "join", "loop", [(C, 710), (C, 730), (30, 730), (30, 290), (C - 15, 290)])
    flow(d, "persist", "close", [(C, bottom(d, "persist")), (C, 824)])
    flow(d, "close", "end", [(C, bottom(d, "close")), (C, 878)])
    return d


# ===========================================================================
# BC 08 - Hoạt động phê duyệt
# ===========================================================================
def bc08():
    d = Diagram(P, "08-activity-approval", "BC 08 - Hoạt động phê duyệt", "ActivityDiagram")
    C, LX, RX, FX = 300, 105, 505, 640
    d.shape("InitialNode", "start", "", C - 10, 10, 20, 20)
    action(d, "send", "Engineer/admin gửi quyết định", C, 46, w=230)
    action(d, "lock", "Khóa và đọc lại đề xuất", C, 98, w=230)
    decision(d, "valid", C, 168, "Pending và còn hạn?", qbox=(C - 160, 158))
    action(d, "exp", "expired nếu quá hạn;\ntrả trạng thái / lỗi", FX, 200, w=170)
    decision(d, "rej", C, 220, "Từ chối?", qbox=(C - 85, 210))
    action(d, "reject", "Ghi rejected\nvà lý do", LX, 255, w=150)
    action(d, "exec", "Ghi executing + người duyệt;\ncommit", C, 255, w=220)
    action(d, "snap", "Nạp kế hoạch lưu;\nchụp before-state", C, 315, w=220)
    action(d, "run", "Executor thực thi", C, 375, w=220)
    decision(d, "ok", C, 435, "Executor thành công?", qbox=(C - 170, 425))
    action(d, "done", "executed;\nxác minh hậu điều kiện", C, 470, w=220)
    action(d, "verify", "Lưu verify_ok riêng", C, 530, w=220)
    action(d, "fail", "Đặt failed và ghi lỗi", RX, 470, w=170)
    decision(d, "m3", C, 600)
    action(d, "commit", "Commit kết quả thực thi", C, 635, w=220)
    decision(d, "m2", C, 700)
    action(d, "note", "Bổ sung ghi chú hội thoại", C, 735, w=220)
    decision(d, "m1", C, 800)
    action(d, "ret", "Trả dữ liệu đề xuất đã cập nhật", C, 835, w=240)
    d.shape("ActivityFinalNode", "end", "", C - 11, 890, 22, 22)
    flow(d, "start", "send", [(C, 30), (C, 46)])
    flow(d, "send", "lock", [(C, bottom(d, "send")), (C, 98)])
    flow(d, "lock", "valid", [(C, bottom(d, "lock")), (C, 153)])
    flow(d, "valid", "rej", [(C, 183), (C, 205)], "Có", label=(C + 6, 182))
    flow(d, "valid", "exp", [(C + 15, 168), (FX, 168), (FX, 200)], "Không", label=(C + 40, 148))
    flow(d, "rej", "reject", [(C - 15, 220), (LX, 220), (LX, 255)], "Có", label=(LX + 6, 224))
    flow(d, "rej", "exec", [(C, 235), (C, 255)], "Duyệt", label=(C + 6, 234))
    flow(d, "exec", "snap", [(C, bottom(d, "exec")), (C, 315)])
    flow(d, "snap", "run", [(C, bottom(d, "snap")), (C, 375)])
    flow(d, "run", "ok", [(C, bottom(d, "run")), (C, 420)])
    flow(d, "ok", "done", [(C, 450), (C, 470)], "Có", label=(C + 6, 449))
    flow(d, "ok", "fail", [(C + 15, 435), (RX, 435), (RX, 470)], "Không", label=(C + 40, 415))
    flow(d, "done", "verify", [(C, bottom(d, "done")), (C, 530)])
    flow(d, "verify", "m3", [(C, bottom(d, "verify")), (C, 585)])
    flow(d, "fail", "m3", [(RX, bottom(d, "fail")), (RX, 600), (C + 15, 600)])
    flow(d, "m3", "commit", [(C, 615), (C, 635)])
    flow(d, "commit", "m2", [(C, bottom(d, "commit")), (C, 685)])
    flow(d, "reject", "m2", [(LX, bottom(d, "reject")), (LX, 700), (C - 15, 700)])
    flow(d, "m2", "note", [(C, 715), (C, 735)])
    flow(d, "note", "m1", [(C, bottom(d, "note")), (C, 785)])
    flow(d, "exp", "m1", [(FX, bottom(d, "exp")), (FX, 800), (C + 15, 800)])
    flow(d, "m1", "ret", [(C, 815), (C, 835)])
    flow(d, "ret", "end", [(C, bottom(d, "ret")), (C, 890)])
    return d


# ===========================================================================
# BC 09 - Vòng đời RCA (from b9d406d: the report step can propose the AI's fix)
# ===========================================================================
def bc09():
    d = Diagram(P, "09-activity-rca", "BC 09 - Vòng đời RCA", "ActivityDiagram")
    C, LC, RC, EX = 380, 228, 560, 55
    d.shape("InitialNode", "start", "", C - 10, 10, 20, 20)
    decision(d, "src", C, 65, "Quét định kỳ?", qbox=(C + 18, 32))
    action(d, "pick", "Chọn namespace / toàn cụm", LC, 100, w=210)  # not "scope": that key names the diagram's package
    action(d, "scan", "Phân tích và xếp hạng\n(xem hoạt động thu thập)", LC, 148, w=210)
    decision(d, "new", LC, 228, "Có triệu chứng\ncritical mới?", qbox=(LC + 20, 210))
    action(d, "mkrun", "Tạo run trigger=scan", LC, 268, w=210)
    action(d, "stop", "Kết thúc\nlượt quét", EX, 268, w=90)
    d.shape("ActivityFinalNode", "end1", "", EX - 11, 330, 22, 22)
    action(d, "check", "Kiểm đầu vào / chống trùng;\ntạo run và chạy nền", RC, 100, w=220)
    action(d, "manual", "Phân tích và xếp hạng\n(xem hoạt động thu thập)", RC, 160, w=220)
    decision(d, "m0", C, 340)
    action(d, "store", "Lưu đồ thị / giả thuyết / cảnh báo;\nstatus=completed", C, 375, w=250)
    decision(d, "need", C, 445, "Cần báo cáo?", qbox=(C - 115, 435))
    action(d, "llm", "Gọi LLM và công cụ kiểm chứng đọc;\nxác thực tham chiếu", C, 480, w=260)
    decision(d, "fix", C, 550, "AI xác nhận nguyên nhân gốc\nvà chọn bản sửa?", qbox=(C - 200, 532))
    action(d, "propose", "Tạo đề xuất chờ duyệt\n(không tự thực thi)", C, 585, w=200)
    decision(d, "m1", C, 655)
    action(d, "report", "Lưu báo cáo hoặc lỗi riêng", C, 690, w=200)
    decision(d, "m2", C, 750)
    action(d, "show", "Hiển thị kết quả;\nmở chat hoặc đề xuất sửa khi chọn", C, 785, w=250)
    d.shape("ActivityFinalNode", "end", "", C - 11, 845, 22, 22)
    # In the empty lower left, so the canvas stays as wide as the boxes (text size in the report).
    note(d, "n", 20, 690, "Lỗi phân tích: lưu lỗi vào run;\nđường quét chưa có run chỉ ghi log.")
    flow(d, "start", "src", [(C, 30), (C, 50)])
    flow(d, "src", "pick", [(C - 15, 65), (LC, 65), pt(d, "pick", "t", LC)], "Có", label=(LC + 60, 46))
    flow(d, "src", "check", [(C + 15, 65), (RC, 65), (RC, 100)], "Thủ công / cảnh báo", label=(C + 30, 68))
    flow(d, "pick", "scan", [pt(d, "pick", "b", LC), pt(d, "scan", "t", LC)])
    flow(d, "scan", "new", [(LC, bottom(d, "scan")), (LC, 213)])
    flow(d, "new", "mkrun", [(LC, 243), (LC, 268)], "Có", label=(LC + 6, 245))
    flow(d, "new", "stop", [(LC - 15, 228), (EX, 228), (EX, 268)], "Không", label=(EX + 8, 208))
    flow(d, "stop", "end1", [(EX, bottom(d, "stop")), (EX, 330)])
    flow(d, "check", "manual", [(RC, bottom(d, "check")), (RC, 160)])
    flow(d, "mkrun", "m0", [(LC, bottom(d, "mkrun")), (LC, 340), (C - 15, 340)])
    flow(d, "manual", "m0", [(RC, bottom(d, "manual")), (RC, 340), (C + 15, 340)])
    flow(d, "m0", "store", [(C, 355), (C, 375)])
    flow(d, "store", "need", [(C, bottom(d, "store")), (C, 430)])
    flow(d, "need", "llm", [(C, 460), (C, 480)], "Có", label=(C + 6, 459))
    flow(d, "need", "m2", [(C + 15, 445), (660, 445), (660, 750), (C + 15, 750)], "Không", label=(C + 40, 425))
    flow(d, "llm", "fix", [(C, bottom(d, "llm")), (C, 535)])
    flow(d, "fix", "propose", [(C, 565), (C, 585)], "Có", label=(C + 6, 564))
    flow(d, "fix", "m1", [(C + 15, 550), (560, 550), (560, 655), (C + 15, 655)], "Không", label=(C + 40, 530))
    flow(d, "propose", "m1", [(C, bottom(d, "propose")), (C, 640)])
    flow(d, "m1", "report", [(C, 670), (C, 690)])
    flow(d, "report", "m2", [(C, bottom(d, "report")), (C, 735)])
    flow(d, "m2", "show", [(C, 765), (C, 785)])
    flow(d, "show", "end", [(C, bottom(d, "show")), (C, 845)])
    return d


# ===========================================================================
# BC 10 - Tuần tự Chat
# ===========================================================================
def bc10():
    s = Seq("10-sequence-chat", "BC 10 - Tuần tự Chat", [
        ("u", "InteractionActor", "Người dùng", 50, 90), ("ui", "InteractionLifeLine", "UI / Proxy", 175, 100),
        ("a", "InteractionLifeLine", "Chat API", 320, 100), ("db", "InteractionLifeLine", "PostgreSQL", 470, 100),
        ("g", "InteractionLifeLine", "Agent", 610, 100)], 655)
    M = s.msg
    M("u", "ui", 85, "Gửi câu hỏi")
    M("ui", "a", 125, "POST stream + token")
    M("a", "db", 175, "Kiểm quyền và\nđọc lịch sử")
    e1 = M("a", "ui", 262, "Lỗi HTTP", ret=True)
    ok = [M("a", "db", 330, "Ghi câu hỏi +\nassistant chờ; commit"),
          M("a", "ui", 370, "Mở SSE", ret=True),
          M("a", "g", 410, "Lịch sử + tool"),
          M("g", "g", 455, "Vòng agent\n(sơ đồ riêng)"),
          M("g", "a", 510, "Nội dung / tool events", ret=True),
          M("a", "ui", 550, "SSE nội dung / tiến độ", ret=True),
          M("a", "db", 600, "Phiên riêng lưu\nphần kết quả thu được"),
          M("a", "ui", 640, "done / error", ret=True)]
    s.frag("alt", "alt", 115, 670, [(195, 280, "Không hợp lệ", [e1]), (280, 655, "Hợp lệ", ok)], ["ui", "a", "db", "g"])
    note(s.d, "n", 290, 680, "Ngắt client vẫn kích hoạt khối lưu cuối.\nLưu thất bại được ghi log.")
    return s.d


# ===========================================================================
# BC 11 - Tuần tự tạo đề xuất
# ===========================================================================
def bc11():
    s = Seq("11-sequence-proposal", "BC 11 - Tuần tự tạo đề xuất", [
        ("c", "InteractionLifeLine", "Chat / RCA", 60, 100), ("p", "InteractionLifeLine", "Planner", 200, 100),
        ("s", "InteractionLifeLine", "Approval\nService", 350, 100), ("x", "InteractionLifeLine", "Dry-run /\nExecutor", 490, 100),
        ("db", "InteractionLifeLine", "PostgreSQL", 620, 100)], 790)
    M = s.msg
    M("c", "p", 90, "Ý định + tham số")
    M("p", "p", 130, "Kiểm ràng buộc;\nlập kế hoạch")
    M("p", "c", 180, "Kế hoạch có cấu trúc", ret=True)
    M("c", "s", 220, "propose(plan, ...)")
    r1 = M("s", "c", 300, "Từ chối; không lưu", ret=True)
    m6 = M("s", "x", 365, "dry_run(plan)")
    m7 = M("x", "s", 405, "ok / diff / ghi chú", ret=True)
    r2 = M("s", "c", 490, "Lỗi, không tạo pending", ret=True)
    m9 = M("s", "db", 570, "Lưu pending + kế hoạch;\ncommit")
    m10 = M("s", "s", 650, "Gọi thực thi")
    m11 = M("s", "c", 730, "approval ID + pending + diff", ret=True)
    s.frag("alt3", "alt", 30, 660, [(595, 670, "Đủ điều kiện auto", [m10]), (670, 745, "Cần quyết định", [m11])],
           ["c", "s"])
    s.frag("alt2", "alt", 20, 670, [(430, 505, "Kiểm tra thất bại", [r2]), (505, 760, "Hợp lệ", [m9, m10, m11])],
           ["c", "s", "db"])
    s.frag("alt1", "alt", 10, 680, [(240, 315, "Chế độ read_only", [r1]),
                                    (315, 775, "Cho phép đề xuất", [m6, m7, r2, m9, m10, m11])], ["c", "s", "x", "db"])
    note(s.d, "n", 200, 815, "Yêu cầu tạo đề xuất kết thúc ở đây.\nLần duyệt của con người là request khác.")
    return s.d


# ===========================================================================
# BC 12 - Tuần tự quyết định
# ===========================================================================
def bc12():
    s = Seq("12-sequence-decision", "BC 12 - Tuần tự quyết định", [
        ("u", "InteractionActor", "Kỹ sư", 50, 80), ("s", "InteractionLifeLine", "API /\nApproval Service", 195, 130),
        ("db", "InteractionLifeLine", "PostgreSQL", 350, 100), ("x", "InteractionLifeLine", "Executor", 480, 100),
        ("k", "InteractionLifeLine", "Hạ tầng", 610, 100)], 955)
    M = s.msg
    M("u", "s", 90, "Approve / Reject")
    M("s", "s", 125, "Kiểm quyền")
    M("s", "db", 185, "Khóa hàng;\nđọc lại trạng thái")
    b1 = [M("s", "db", 265, "expired nếu cần"), M("s", "u", 300, "Lỗi trạng thái", ret=True)]
    rj = M("s", "db", 395, "rejected + lý do;\ncommit")
    ap = [M("s", "db", 475, "executing;\ncommit"), M("s", "x", 510, "snapshot(plan)"), M("x", "k", 545, "Đọc before-state"),
          M("s", "x", 580, "execute(plan lưu)"), M("x", "k", 615, "Thực thi"), M("k", "x", 650, "Kết quả / lỗi", ret=True),
          M("x", "s", 685, "ok + output", ret=True)]
    vf = [M("s", "k", 770, "Verifier đọc\nhậu điều kiện"), M("k", "s", 805, "verify_ok", ret=True)]
    last = M("s", "db", 860, "executed / failed;\nlưu verify; commit")
    tail = [M("s", "db", 902, "Ghi chú hội thoại"), M("s", "u", 937, "Kết quả cập nhật", ret=True)]
    s.frag("opt", "opt", 140, 660, [(705, 820, "Executor thành công", vf)], ["s", "db", "x", "k"])
    s.frag("alt2", "alt", 130, 670, [(325, 410, "Reject", [rj]), (410, 875, "Approve", ap + vf + [last])],
           ["s", "db", "x", "k"])
    s.frag("alt1", "alt", 15, 680, [(205, 315, "Không pending / hết hạn", b1),
                                    (315, 952, "Hợp lệ", [rj] + ap + vf + [last] + tail)], ["u", "s", "db", "x", "k"])
    return s.d


# ===========================================================================
# BC 13 - Tuần tự RCA
# ===========================================================================
def bc13():
    s = Seq("13-sequence-rca", "BC 13 - Tuần tự RCA", [
        ("u", "InteractionActor", "Người dùng", 50, 90), ("a", "InteractionLifeLine", "RCA API", 180, 100),
        ("db", "InteractionLifeLine", "PostgreSQL", 320, 100), ("p", "InteractionLifeLine", "Pipeline", 460, 100),
        ("e", "InteractionLifeLine", "Nguồn\nbằng chứng", 630, 100)], 895)
    M = s.msg
    M("u", "a", 90, "POST /rca/runs")
    M("a", "a", 135, "Kiểm đầu vào\nvà quyền")
    M("a", "db", 185, "Tạo run; commit")
    M("a", "p", 222, "spawn tác vụ nền")
    M("a", "u", 258, "202 + run ID", ret=True)
    M("p", "e", 310, "Snapshot / events /\ntelemetry")
    M("e", "p", 347, "Dữ liệu + cảnh báo", ret=True)
    M("p", "p", 400, "Detector → đồ thị\n→ xếp hạng")
    # Each operand's guard sits 21-36 px under its top: the first message label starts below that.
    f = M("p", "db", 495, "failed + lỗi")
    okm = M("p", "db", 592, "Lưu giả thuyết;\ncompleted")
    rep = M("p", "p", 707, "report_job: báo cáo, tự\nđề xuất bản sửa (sơ đồ riêng)")
    s.frag("opt", "opt", 270, 680, [(612, 742, "Cần báo cáo", [rep])], ["p"])
    s.frag("alt", "alt", 260, 690, [(430, 510, "Phân tích lỗi", [f]), (510, 757, "Thành công", [okm, rep])], ["db", "p"])
    M("u", "a", 805, "Stream / đọc run")
    M("a", "db", 850, "Kiểm quyền và\nđọc trạng thái")
    M("a", "u", 885, "Tiến độ / kết quả", ret=True)
    return s.d


# ===========================================================================
# BC 14 - Triển khai
# ===========================================================================
def bc14():
    d = Diagram(P, "14-deployment", "BC 14 - Triển khai", "DeploymentDiagram")
    S = d.shape
    # Node names sit at the top left (alignment 0); every connector crosses a node top to the right of its name.
    S("Node", "n-user", "Máy người dùng", 230, 10, 200, 85, align=0)
    S("Artifact", "b", "Trình duyệt", 250, 42, 160, 40, parent="n-user")
    S("Node", "n-fe", "Frontend Pod", 230, 140, 200, 85, align=0)
    S("Artifact", "f", "Next.js + Proxy", 250, 172, 160, 40, parent="n-fe")
    S("Node", "n-be", "Backend Pod (1 replica)", 210, 270, 240, 100, align=0)
    S("Artifact", "a", "FastAPI (1 worker)\nAgent / RCA / Scanner", 225, 305, 210, 50, parent="n-be")
    S("Node", "db", "PostgreSQL", 20, 290, 130, 60, align=0)
    S("Node", "llm", "LLM / MCP /\nLangfuse", 510, 150, 150, 70, align=0)
    S("Node", "n-sb", "Sandbox Pod\n(tùy cấu hình)", 20, 430, 180, 105, align=0)
    S("Artifact", "sb", "runner / CLI", 35, 480, 150, 40, parent="n-sb")
    S("Node", "n-k", "Cụm đích", 310, 430, 380, 130, align=0)
    S("Artifact", "k", "Kubernetes API", 325, 470, 115, 40, parent="n-k")
    S("Artifact", "o", "Prometheus /\nLoki / Tempo", 455, 470, 110, 52, parent="n-k")
    S("Artifact", "am", "Alertmanager", 580, 470, 95, 40, parent="n-k")
    L = d.link
    L("Dependency", "b", "f", [pt(d, "b", "b", 385), pt(d, "f", "t", 385)], "HTTPS", label=(391, 112))
    L("Dependency", "f", "a", [pt(d, "f", "b", 385), pt(d, "a", "t", 385)], "HTTP / SSE", label=(391, 238))
    L("Dependency", "a", "db", [pt(d, "a", "l", 320), pt(d, "db", "r", 320)], "SQL", label=(160, 300))
    L("Dependency", "a", "llm", [pt(d, "a", "r", 320), (585, 320), pt(d, "llm", "b", 585)], "HTTPS", label=(591, 262))
    L("Dependency", "a", "sb", [pt(d, "a", "b", 255), (255, 400), (160, 400), pt(d, "sb", "t", 160)], "exec",
      label=(166, 404))
    L("Dependency", "a", "k", [pt(d, "a", "b", 395), pt(d, "k", "t", 395)], "API", label=(356, 400))
    L("Dependency", "a", "o", [pt(d, "a", "b", 425), (425, 410), (510, 410), pt(d, "o", "t", 510)], "HTTP đọc",
      label=(440, 390))
    L("Dependency", "am", "a", [pt(d, "am", "t", 627), (627, 340), pt(d, "a", "r", 340)], "Webhook", label=(633, 395))
    L("Dependency", "sb", "k", [pt(d, "sb", "r", 500), pt(d, "k", "l", 500)], "Quyền sandbox", label=(200, 503))
    return d


# ===========================================================================
# BC 15 - Trạng thái phê duyệt
# ===========================================================================
def bc15():
    d = Diagram(P, "15-state-approval", "BC 15 - Trạng thái phê duyệt", "StateDiagram")
    S = d.shape
    C = 360
    S("InitialPseudoState", "init", "", C - 10, 10, 20, 20)
    # The main path runs down the middle (pending -> executing -> executed); the other outcomes branch to the sides.
    S("State2", "pending", "Đang chờ\npending", C - 60, 75, 120, 46)
    S("State2", "rejected", "Từ chối\nrejected", 110, 215, 110, 46)
    S("State2", "running", "Đang chạy\nexecuting", C - 65, 215, 130, 46)
    S("State2", "expired", "Hết hạn\nexpired", 520, 215, 110, 46)
    S("State2", "done", "Đã thực thi\nexecuted", C - 65, 375, 130, 46)
    S("State2", "failed", "Thất bại\nfailed", 520, 375, 110, 46)
    for k, x, y in (("f-rej", 155, 300), ("f-exp", 650, 228), ("f-done", C - 10, 465), ("f-fail", 565, 465)):
        S("FinalState2", k, "", x, y, 20, 20)
    T = d.link
    T("Transition2", "init", "pending", [(C, 30), pt(d, "pending", "t")], "đề xuất qua kiểm tra", label=(C + 8, 42))
    T("Transition2", "pending", "running", [pt(d, "pending", "b"), pt(d, "running", "t")], "approve hợp lệ\nhoặc auto",
      label=(C + 6, 150))
    T("Transition2", "pending", "rejected", [pt(d, "pending", "l"), (165, 98), pt(d, "rejected", "t", 165)], "từ chối hợp lệ",
      label=(175, 78))
    T("Transition2", "pending", "expired", [pt(d, "pending", "r"), (575, 98), pt(d, "expired", "t", 575)],
      "phát hiện đã quá hạn", label=(440, 78))
    ok = "executor ok; lưu kết quả\nxác minh riêng"
    T("Transition2", "running", "done", [pt(d, "running", "b"), pt(d, "done", "t")], ok,
      label=(C - 6 - text_width(ok), 300))
    T("Transition2", "running", "failed", [pt(d, "running", "b", C + 40), (C + 40, 320), (575, 320), pt(d, "failed", "t", 575)],
      "executor lỗi", label=(455, 302))
    T("Transition2", "rejected", "f-rej", [pt(d, "rejected", "b", 165), (165, 300)])
    T("Transition2", "expired", "f-exp", [pt(d, "expired", "r", 238), (650, 238)])
    T("Transition2", "done", "f-done", [pt(d, "done", "b"), (C, 465)])
    T("Transition2", "failed", "f-fail", [pt(d, "failed", "b", 575), (575, 465)])
    note(d, "n", 20, 370, "verify_ok có thể false hoặc null.\nReverify cập nhật xác minh.\nRevert tạo Approval mới.")
    nx, ny, nw, nh = d.box("n")
    d.link("Anchor", "n", "done", [(nx + nw, 398), pt(d, "done", "l", 398)], dashed=True)
    return d


# ===========================================================================
# BC 16-19, 23, 24 - ERD (physical tables of the reference model)
# ===========================================================================
def bc16():
    """Overview of the core tables, keys only, with all 14 foreign keys among them (the report shows the
    same tables with every column in BC 23 and BC 24). One crossing: thread_id passes run_id."""
    d = Diagram(P, "16-erd-core", "BC 16 - ERD nghiệp vụ lõi", "ERDiagram")
    pos = {"refresh_tokens": (20, 10), "users": (260, 10), "chat_threads": (20, 130), "messages": (20, 260),
           "tool_calls": (20, 370), "rca_runs": (260, 130), "rca_hypotheses": (260, 300), "approvals": (500, 130)}
    for t, (x, y) in pos.items():
        table(d, t, x, y, mode="keys")
    fk(d, "refresh_tokens", "user_id", [pt(d, "users", "l", 34), pt(d, "refresh_tokens", "r", 34)])
    fk(d, "chat_threads", "user_id", [pt(d, "users", "b", 280), (280, 100), (100, 100), pt(d, "chat_threads", "t", 100)])
    fk(d, "rca_runs", "requested_by", [pt(d, "users", "b", 330), pt(d, "rca_runs", "t", 330)])
    fk(d, "approvals", "requested_by", [pt(d, "users", "r", 24), (640, 24), pt(d, "approvals", "t", 640)])
    fk(d, "approvals", "decided_by", [pt(d, "users", "r", 44), (600, 44), pt(d, "approvals", "t", 600)])
    fk(d, "chat_threads", "rca_run_id", [pt(d, "rca_runs", "l", 172), pt(d, "chat_threads", "r", 172)])
    fk(d, "rca_runs", "approval_id", [pt(d, "approvals", "l", 172), pt(d, "rca_runs", "r", 172)])
    fk(d, "approvals", "thread_id", [pt(d, "chat_threads", "r", 200), (225, 200), (225, 262), (540, 262),
                                     pt(d, "approvals", "b", 540)])
    ax, ay, aw, ah = d.box("approvals")
    fk(d, "approvals", "reverts_id", [(ax + aw, 160), (ax + aw + 28, 160), (ax + aw + 28, 205), (ax + aw, 205)])
    fk(d, "messages", "thread_id", [pt(d, "chat_threads", "b", 100), pt(d, "messages", "t", 100)])
    fk(d, "tool_calls", "message_id", [pt(d, "messages", "b", 100), pt(d, "tool_calls", "t", 100)])
    fk(d, "tool_calls", "approval_id", [pt(d, "approvals", "b", 640), (640, 420), pt(d, "tool_calls", "r", 420)])
    fk(d, "rca_hypotheses", "run_id", [pt(d, "rca_runs", "b", 330), pt(d, "rca_hypotheses", "t", 330)])
    return d


def bc17():
    """Two columns: the built-in and custom tools with their run history, then the MCP catalogue."""
    d = Diagram(P, "17-erd-tools", "BC 17 - ERD công cụ MCP", "ERDiagram")
    left = ("tool_settings", "custom_tools", "tool_runs")
    y = 10
    for t in left:
        _, _, w, h = table(d, t, 20, y)
        y += h + 50
    x2 = 20 + max(table_size(t)[0] for t in left) + 70
    sx, sy, sw, sh = table(d, "mcp_servers", x2, 10)
    mx, my, mw, mh = table(d, "mcp_tools", x2, sy + sh + 60)
    fk(d, "mcp_tools", "server_id", [(x2 + 60, sy + sh), (x2 + 60, my)])
    note(d, "n", x2, my + mh + 40, "updated_by, created_by, actor_id\nvà policy_updated_by là khóa ngoại\ntới bảng users.")
    return d


def bc18():
    d = Diagram(P, "18-erd-skills", "BC 18 - ERD kỹ năng", "ERDiagram")
    ux, uy, uw, uh = table(d, "users", 20, 10)
    sx, sy, sw, sh = table(d, "skills", 20, uy + uh + 70)
    fx, fy, fw, fh = table(d, "skill_files", 20, sy + sh + 60)
    rx, ry, rw, rh = table(d, "skill_runs", max(ux + uw, sx + sw) + 90, 10)
    fk(d, "skills", "created_by", [(60, uy + uh), (60, sy)])
    fk(d, "skills", "updated_by", [(140, uy + uh), (140, sy)])
    fk(d, "skill_files", "skill_name", [(80, sy + sh), (80, fy)])
    note(d, "n", rx, ry + rh + 40, "skill là tên lưu lịch sử, không phải FK.\nLịch sử còn giữ khi kỹ năng thay đổi.",
         anchor="skill_runs", pts=[(rx + 60, ry + rh + 40), (rx + 60, ry + rh)])
    return d


def bc19():
    d = Diagram(P, "19-erd-settings", "BC 19 - ERD cấu hình trọng số", "ERDiagram")
    ux, uy, uw, uh = table(d, "users", 20, 10)
    cx, cy, cw, ch = table(d, "settings_changes", ux + uw + 70, 10)
    ox, oy, ow, oh = table(d, "settings_overrides", 20, uy + uh + 70)
    wx, wy, ww, wh = table(d, "rca_weights", cx, oy)
    fk(d, "settings_overrides", "updated_by", [pt(d, "users", "b", 80), pt(d, "settings_overrides", "t", 80)])
    fk(d, "settings_changes", "actor_id", [pt(d, "users", "r", 60), pt(d, "settings_changes", "l", 60)])
    note(d, "n", wx, wy + wh + 40, "key nhận diện loại sự kiện\nhoặc luật. Không có FK\ntới rca_hypotheses.",
         anchor="rca_weights", pts=[(wx + 60, wy + wh + 40), pt(d, "rca_weights", "b", wx + 60)])
    return d


def bc23():
    d = Diagram(P, "23-erd-chat", "BC 23 - ERD tài khoản hội thoại", "ERDiagram")
    ux, uy, uw, uh = table(d, "users", 20, 10)
    rx, ry, rw, rh = table(d, "refresh_tokens", 20, uy + uh + 70)
    tx, ty, tw, th = table(d, "chat_threads", max(ux + uw, rx + rw) + 90, 10)
    mx, my, mw, mh = table(d, "messages", tx, ty + th + 70)
    cx, cy, cw, ch = table(d, "tool_calls", 20, ry + rh + 70)
    fk(d, "refresh_tokens", "user_id", [(80, uy + uh), (80, ry)])
    fk(d, "chat_threads", "user_id", [(ux + uw, 60), (tx, 60)])
    fk(d, "messages", "thread_id", [(tx + 80, ty + th), (tx + 80, my)])
    fk(d, "tool_calls", "message_id", [(mx, my + mh - 60), (cx + cw + 45, my + mh - 60), (cx + cw + 45, cy + 40), (cx + cw, cy + 40)])
    return d


def bc24():
    d = Diagram(P, "24-erd-rca", "BC 24 - ERD phê duyệt RCA", "ERDiagram")
    ax, ay, aw, ah = table(d, "approvals", 60, 10)
    rx, ry, rw, rh = table(d, "rca_runs", ax + aw + 90, 10)
    hx, hy, hw, hh = table(d, "rca_hypotheses", rx, ry + rh + 70)
    fk(d, "approvals", "reverts_id", [(ax, 60), (25, 60), (25, 120), (ax, 120)])
    fk(d, "rca_runs", "approval_id", [(ax + aw, 60), (rx, 60)])
    fk(d, "rca_hypotheses", "run_id", [(rx + 80, ry + rh), (rx + 80, hy)])
    return d


# ===========================================================================
# BC 20 - Thu thập bằng chứng RCA
# ===========================================================================
def bc20():
    d = Diagram(P, "20-activity-evidence", "BC 20 - Thu thập bằng chứng RCA", "ActivityDiagram")
    C = 260
    d.shape("InitialNode", "start", "", C - 10, 10, 20, 20)
    y = 48
    steps = [("snap", "Đọc snapshot Kubernetes;\ndựng topology"), ("deps", "Tìm phụ thuộc và chọn phạm vi"),
             ("events", "Thu Kubernetes Events\nvà thay đổi từ Approval"), ("det", "Detector Pod / workload /\nnode / thay đổi")]
    prev = "start"
    for k, n in steps:
        action(d, k, n, C, y, w=240)
        flow(d, prev, k, [(C, 30 if prev == "start" else bottom(d, prev)), (C, y)])
        prev, y = k, bottom(d, k) + 20
    d.shape("ForkNode", "fork", "", 40, y, 440, 6)
    flow(d, prev, "fork", [(C, bottom(d, prev)), (C, y)])
    yf = y + 28
    for k, n, cx in (("m", "Detector metrics\nPrometheus", 100), ("l", "Detector logs\nLoki", C), ("t", "Detector traces\nTempo", 420)):
        action(d, k, n, cx, yf, w=140)
        flow(d, "fork", k, [(cx, y + 6), (cx, yf)])
    yj = bottom(d, "m") + 22
    d.shape("JoinNode", "join", "", 40, yj, 440, 6)
    for k, cx in (("m", 100), ("l", C), ("t", 420)):
        flow(d, k, "join", [(cx, bottom(d, k)), (cx, yj)])
    yd = yj + 45
    decision(d, "dep", C, yd, "Có namespace phụ thuộc mới?", qbox=(C + 20, yd - 30))
    flow(d, "join", "dep", [(C, yj + 6), (C, yd - 15)])
    action(d, "more", "Đọc thêm sự kiện và chạy detector\ntrên phần phạm vi mới", C, yd + 40, w=260)
    flow(d, "dep", "more", [(C, yd + 15), (C, yd + 40)], "Có", label=(C + 6, yd + 16))
    ym = bottom(d, "more") + 35
    decision(d, "merge", C, ym)
    flow(d, "more", "merge", [(C, bottom(d, "more")), (C, ym - 15)])
    flow(d, "dep", "merge", [(C - 15, yd), (70, yd), (70, ym), (C - 15, ym)], "Không", label=(80, yd - 20))
    y = ym + 35
    prev = "merge"
    for k, n in (("graph", "Chọn seed; dựng đồ thị\nbằng luật nhân quả và trọng số"),
                 ("rank", "Personalized PageRank;\nđiều chỉnh prior và chọn top-k"),
                 ("out", "Trả giả thuyết, chuỗi giải thích\nvà cảnh báo về bằng chứng")):
        action(d, k, n, C, y, w=260)
        flow(d, prev, k, [(C, ym + 15 if prev == "merge" else bottom(d, prev)), (C, y)])
        prev, y = k, bottom(d, k) + 20
    d.shape("ActivityFinalNode", "end", "", C - 11, y, 22, 22)
    flow(d, prev, "end", [(C, bottom(d, prev)), (C, y)])
    return d


# ===========================================================================
# BC 21 - Tuần tự vòng Agent
# ===========================================================================
def bc21():
    s = Seq("21-sequence-agent", "BC 21 - Tuần tự vòng Agent", [
        ("g", "InteractionLifeLine", "Agent", 70, 100), ("l", "InteractionLifeLine", "LLM", 210, 100),
        ("t", "InteractionLifeLine", "Tool Guard", 360, 100), ("i", "InteractionLifeLine", "Tích hợp /\nApproval", 530, 100)], 760)
    M = s.msg
    loop = [M("g", "l", 140, "Thông điệp + schema"), M("l", "g", 178, "Nội dung / tool call", ret=True)]
    tool = [M("g", "t", 260, "Tên và tham số"), M("t", "t", 297, "Kiểm tra guard")]
    rd = M("t", "i", 385, "Đọc bằng chứng")
    pr = M("t", "i", 470, "Lập kế hoạch;\npropose thay đổi")
    tool += [rd, pr, M("i", "t", 530, "Kết quả / lỗi", ret=True), M("t", "t", 578, "Che dữ liệu nhạy cảm;\nđánh dấu untrusted"),
             M("t", "g", 630, "ToolMessage", ret=True)]
    s.frag("alt", "alt", 300, 610, [(325, 400, "Tool đọc", [rd]), (400, 490, "Tool đề xuất", [pr])], ["t", "i"])
    s.frag("opt", "opt", 25, 620, [(200, 650, "Có tool call", tool)], ["g", "t", "i"])
    s.frag("loop", "loop", 15, 630, [(80, 665, "Còn vòng công cụ (tối đa 10)", loop + tool)], ["g", "l", "t", "i"])
    M("g", "l", 705, "Hết ngân sách: tổng hợp")
    M("l", "g", 745, "Câu trả lời cuối", ret=True)
    return s.d


# ===========================================================================
# BC 22 - Tuần tự báo cáo RCA (from b9d406d: the AI's fix is proposed before the report is stored)
# ===========================================================================
def bc22():
    s = Seq("22-sequence-report", "BC 22 - Tuần tự báo cáo RCA", [
        ("r", "InteractionLifeLine", "Report Service", 75, 120), ("db", "InteractionLifeLine", "PostgreSQL", 230, 100),
        ("l", "InteractionLifeLine", "LLM", 360, 100), ("t", "InteractionLifeLine", "Tool đọc", 480, 100),
        ("ap", "InteractionLifeLine", "Approval\nService", 610, 100)], 870)
    M = s.msg
    M("r", "db", 90, "Đọc run / giả thuyết")
    M("db", "r", 127, "Bằng chứng + bản sửa", ret=True)
    M("r", "db", 164, "report_status=running")
    lp = [M("r", "l", 250, "Ngữ cảnh + công cụ"), M("l", "r", 288, "Nội dung / tool calls", ret=True)]
    more = [M("r", "t", 368, "Truy vấn đọc"), M("t", "r", 403, "Bằng chứng untrusted", ret=True)]
    s.frag("opt1", "opt", 30, 540, [(308, 420, "Cần bằng chứng thêm", more)], ["r", "t"])
    s.frag("loop", "loop", 20, 550, [(190, 435, "Trong ngân sách kiểm chứng", lp + more)], ["r", "l", "t"])
    M("r", "r", 485, "Kiểm tra rank /\nevidence / fix")
    # opt2 starts under the guard of the alt's first operand; its first message under its own guard.
    fx = [M("r", "ap", 642, "propose(bản sửa): dry-run,\nlưu pending"), M("ap", "r", 680, "approval ID", ret=True)]
    s.frag("opt2", "opt", 30, 670, [(562, 697, "AI xác nhận nguyên nhân gốc và chọn bản sửa", fx)], ["r", "ap"])
    done = M("r", "db", 752, "Lưu báo cáo, auto_fix;\nreport_status=done")
    err = M("r", "db", 845, "Lưu lỗi báo cáo;\nreport_status=failed")
    s.frag("alt", "alt", 20, 680, [(510, 767, "Kết quả hợp lệ", fx + [done]), (767, 860, "Lỗi LLM / xử lý", [err])],
           ["r", "db", "l", "t", "ap"])
    note(s.d, "n", 20, 895, "Không thay thế thứ hạng đã lưu.")
    return s.d


BUILDERS = [bc01, bc02, bc03, bc04, bc05, bc06, bc07, bc08, bc09, bc10, bc11, bc12, bc13, bc14, bc15, bc16, bc17,
            bc18, bc19, bc20, bc21, bc22, bc23, bc24]

if __name__ == "__main__":
    built = []
    for fn in BUILDERS:
        d = fn()
        built.append({"key": d.key, "name": d.e.get("name"), "id": d.e.get("id"),
                      "shapes": len(list(d.e.iter("Shape"))), "connectors": len(d.connectors)})
    P.write(OUT / "bao-cao-native.xml")
    (OUT / "diagram-index.json").write_text(json.dumps(built, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    (OUT / "diagram-list.txt").write_text("\n".join(x["name"] for x in built) + "\n", encoding="utf-8")
    print(f"{len(built)} diagrams, {sum(x['shapes'] for x in built)} shapes, {sum(x['connectors'] for x in built)} connectors")
