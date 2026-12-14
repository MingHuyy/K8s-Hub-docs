"""Build native, editable Visual Paradigm XML for the Chapter 2 diagrams (BC 30 onwards).

Chapter 2 follows the analysis and design chapter of the reference thesis: use case diagrams
with a filled system boundary, «Include» / «Extend» and extension points; activity diagrams in
swimlanes; an analysis class diagram with enumerations; sequence diagrams whose lifelines are
robustness icons (boundary "Web", control "System", entity "Database") with activations and
hierarchical message numbers (1, 1.1, 3.1.2); state diagrams; package diagrams. Every shape,
connector and label position is authored here; nothing is laid out by VP.

  python build_vp_ch2.py      # writes ../bao-cao-ch2-native.xml

Flows checked against the application at b9d406d (build #6, 06/12/2026); sources are listed in
latex/DOI-CHIEU.txt.
"""
from pathlib import Path
import math
import sys
import xml.etree.ElementTree as E

sys.path.insert(0, str(Path(__file__).resolve().parent))
from vpxml import Project, Diagram as _Diagram, prop, text_width, BLUE, CLEAR  # noqa: E402


class Diagram(_Diagram):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.link_pad = 12  # room for arrowheads in the clip box VP derives from the connector bounds

sys.stdout.reconfigure(encoding="utf-8")
HERE = Path(__file__).resolve().parent
OUT = HERE.parent  # uml/BaoCao
SEED = "k8shub-report-20261209-ch2:"  # distinct from BC 01-24 and BC 25-29 ids
DOC = "Báo cáo K8s-Hub, chương 2; đối chiếu mã nguồn b9d406d (build Jenkins #6, 06/12/2026)."
P = Project(SEED, DOC)
FONT = 12


# ---------------------------------------------------------------------------
# Common shapes
# ---------------------------------------------------------------------------
def edge(d, key, side, at=None):
    """A point on the edge of a shape: side t, b, l or r; at is the absolute x (t, b) or y (l, r)."""
    x, y, w, h = d.box(key)
    if side in ("t", "b"):
        return (x + w / 2 if at is None else at, y if side == "t" else y + h)
    return (x if side == "l" else x + w, y + h / 2 if at is None else at)


def actor(d, key, name, x, y, parent=None):
    d.shape("Actor", key, name, x, y, 30, 55, fill=BLUE, parent=parent)


def ell(d, key, toward):
    """The point where the line from the centre of ellipse `key` towards `toward` leaves the ellipse."""
    x, y, w, h = d.box(key)
    cx, cy = x + w / 2, y + h / 2
    dx, dy = toward[0] - cx, toward[1] - cy
    t = 1 / math.sqrt((dx / (w / 2)) ** 2 + (dy / (h / 2)) ** 2)
    return (cx + dx * t, cy + dy * t)


def hand(d, key, side="r"):
    """The hand of a stick figure: where its associations start."""
    x, y, w, h = d.box(key)
    return (x + w if side == "r" else x, y + 22)


def mid_label(p, q, text, above=True):
    """Top-left of a caption centred on segment p-q: above it when the segment is flat, beside it when steep."""
    w = text_width(text)
    mx, my = (p[0] + q[0]) / 2, (p[1] + q[1]) / 2
    if abs(q[0] - p[0]) >= abs(q[1] - p[1]):
        return (mx - w / 2, my - 19 if above else my + 2)
    return (mx + 4, my - 9)


# ---------------------------------------------------------------------------
# Use case diagrams
# ---------------------------------------------------------------------------
class UC:
    """A use case diagram in the reference style: filled system boundary, blue use cases."""

    def __init__(self, key, title, system, box):
        self.d = Diagram(P, key, title, "UseCaseDiagram")
        x, y, w, h = box
        self.d.shape("System", "sys", system, x, y, w, h, fill=BLUE)

    def case(self, key, name, x, y, w=None, h=40, ext=0):
        """ext: number of extension points listed under the name (the height grows with them)."""
        w = w or round(max(120, text_width(name) + 34))
        props = None
        if ext:
            props = {"showExtensionPoint": (True, "BooleanProperty")}
            h = max(h, 40 + 16 * ext)
        self.d.shape("UseCase", key, name, x, y, w, h, parent="sys", props=props)

    def actor(self, key, name, x, y):
        actor(self.d, key, name, x, y)

    def assoc(self, a, b, pts=None):
        """a: the actor; by default from its hand to the edge of the ellipse b."""
        if pts is None:
            side = "r" if self.d.center(b)[0] > self.d.center(a)[0] else "l"
            p = hand(self.d, a, side)
            pts = [p, ell(self.d, b, p)]
        self.d.link("Association", a, b, pts)

    def pair(self, a, b):
        ca, cb = self.d.center(a), self.d.center(b)
        return [ell(self.d, a, cb), ell(self.d, b, ca)]

    def include(self, a, b, pts=None, label=None):
        """a includes b (arrow at b)."""
        pts = pts or self.pair(a, b)
        self.d.link("Include", a, b, pts, "«Include»", label=label or mid_label(pts[0], pts[-1], "«Include»"),
                    dashed=True)

    def extend(self, base, ext, point, pts=None, label=None):
        """ext extends base at extension point `point` (VP draws the arrow at base, the "from" end)."""
        pts = pts or self.pair(base, ext)
        self.d.link("Extend", base, ext, pts, "«Extend»", label=label or mid_label(pts[0], pts[-1], "«Extend»"),
                    dashed=True, extension_point=point)

    def general(self, specific, general, pts):
        """Generalization: VP draws the triangle at the "from" end, the general element."""
        self.d.link("Generalization", general, specific, pts)


# ---------------------------------------------------------------------------
# Activity diagrams in swimlanes
# ---------------------------------------------------------------------------
class Act:
    AFONT = 11

    def __init__(self, key, title, lanes, height, x=10, y=10, head=22):
        """lanes: [(name, width)]"""
        self.d = Diagram(P, key, title, "ActivityDiagram")
        self.xs = self.d.swimlane("lane", x, y, lanes, height, head=head)
        self.ws = [w for _, w in lanes]
        self.members = [[] for _ in lanes]

    def cx(self, lane, frac=0.5):
        return self.xs[lane] + self.ws[lane] * frac

    def _add(self, lane, key):
        self.members[lane].append(key)

    def action(self, key, lane, name, cx, y, w=None, h=None):
        lines = name.count("\n") + 1
        w = w or round(max(100, text_width(name, bold=True, size=self.AFONT) + 20))
        h = h or (14 * lines + 18)
        self.d.shape("ActivityAction", key, name, cx - w / 2, y, w, h, fill=BLUE, font=self.AFONT, bold=True)
        self._add(lane, key)

    def decision(self, key, lane, cx, cy, question=None, qbox=None):
        """A 26 px diamond; the question is written at qbox (x, y), below-right by default."""
        if question:
            lines = question.count("\n") + 1
            w = text_width(question, size=self.AFONT) + 4
            qx, qy = qbox if qbox else (cx + 8, cy + 12)
            self.d.shape("DecisionNode", key, question, cx - 13, cy - 13, 26, 26, fill=BLUE, font=self.AFONT,
                         caption=(qx, qy, w, 15 * lines + 4))
        else:
            self.d.shape("MergeNode", key, "", cx - 13, cy - 13, 26, 26, fill=BLUE)
        self._add(lane, key)

    def start(self, key, lane, cx, y):
        self.d.shape("InitialNode", key, "", cx - 10, y, 20, 20)
        self._add(lane, key)

    def end(self, key, lane, cx, y):
        self.d.shape("ActivityFinalNode", key, "", cx - 11, y, 22, 22)
        self._add(lane, key)

    def bar(self, key, lane, cx, y, w=120, kind="JoinNode"):
        self.d.shape(kind, key, "", cx - w / 2, y, w, 6)
        self._add(lane, key)

    def flow(self, a, b, pts, label=None, at=None):
        """label: Yes / No style text on the flow, written at `at` (x, y)."""
        self.d.link("ControlFlow", a, b, pts, label or "", label=at)

    def edge(self, key, side, at=None):
        return edge(self.d, key, side, at)

    def finish(self):
        for i, keys in enumerate(self.members):
            if keys:
                self.d.lane_add("lane", i, keys)
        return self.d


# ---------------------------------------------------------------------------
# Sequence diagrams with robustness icons
# ---------------------------------------------------------------------------
class RSeq:
    AW = 12  # activation width

    def __init__(self, key, title, parts, length, top=10):
        """parts: [(key, stereotype, name, centre x)]; stereotype is actor, boundary, control or entity."""
        self.d = Diagram(P, key, title, "InteractionDiagram", robustness=True)
        self.X = {}
        for k, st, name, cx in parts:
            self.X[k] = cx
            if st == "actor":
                self.d.shape("InteractionActor", k, name, cx - 25, top, 50, length, fill=BLUE)
            else:
                w = max(90, text_width(name) + 10)
                self.d.shape("InteractionLifeLine", k, name, cx - w / 2, top, w, length)
                self.d.stereotype(k, st, "InteractionLifeLine")
        self.cx = {}

    def act(self, key, life, y0, y1, level=0):
        """An activation bar on lifeline `life`; nested bars (level 1, 2) are shifted right."""
        cx = self.X[life] + 6 * level
        self.d.shape("Activation", key, "", cx - self.AW / 2, y0, self.AW, y1 - y0, parent=life, own=True, fill=BLUE)
        self.cx[key] = cx
        return key

    def msg(self, a, b, y, name, seq, ret=False, label=None):
        """A message between two activation bars (or lifelines) at height y."""
        ax, bx = self.cx.get(a, self.X.get(a)), self.cx.get(b, self.X.get(b))
        half = self.AW / 2
        if ax == bx or (a in self.cx and b in self.cx and abs(ax - bx) < 20):  # self call into a nested bar
            pts = [(ax + half, y), (ax + half + 34, y), (ax + half + 34, y + 16), (bx + half, y + 16)]
            if label is None:
                label = (ax + half + 4, y - 20)
        else:
            sx = ax + (half if bx > ax else -half) if a in self.cx else ax
            ex = bx + (-half if bx > ax else half) if b in self.cx else bx
            pts = [(sx, y), (ex, y)]
        return self.d.link("Message", a, b, pts, name, label=label, returning=ret, seq=seq)

    def selfmsg(self, a, b, y, name, seq):
        """A self call: the loop on the right of the bar, the label above it, as in the reference figure."""
        return self.msg(a, b, y, name, seq)

    def frag(self, key, operator, x0, x1, operands, covered):
        """operands: [(top, bottom, guard, [message ids])]."""
        d = self.d
        y0, y1 = operands[0][0], operands[-1][1]
        d.shape("CombinedFragment", key, operator, x0, y0, x1 - x0, y1 - y0, z=1)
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


# ---------------------------------------------------------------------------
# Class and state diagrams
# ---------------------------------------------------------------------------
def cls(d, key, name, x, y, attrs=(), ops=(), w=None, enum=None):
    """A blue Class shape sized to its compartments (VP draws 14 px per member);
    enum: literals of an «enumeration»."""
    members = list(enum) if enum else [a.replace(":", " : ") for a in attrs]
    texts = [name] + members + list(ops) + (["<<enumeration>>"] if enum else [])
    w = w or round(max(text_width(t, bold=(t == name)) for t in texts) + 12)
    h = 22 + (14 if enum else 0) + 14 * max(1, len(members)) + 8 + (14 * len(ops) + 8 if ops else 0)
    props = {"visibilityStyle": (2, "IntegerProperty"), "requestResetCaptionSize": (True, "BooleanProperty")}
    if enum:
        props["showEnumerationLiteralType"] = (1, "IntegerProperty")
    d.shape("Class", key, name, x, y, w, h, props=props)
    if enum:
        d.enumeration(key, enum)
    else:
        d.classifier(key, [a.replace(":", " :", 1) if ":" in a else a for a in attrs], ops)
    return x, y, w, h


def state(d, key, name, x, y, w=None, h=40):
    w = w or round(max(100, text_width(name) + 24))
    d.shape("State2", key, name, x, y, w, h, fill=BLUE)
    return x, y, w, h


# ===========================================================================
# BC 30-36 - Use case diagrams
# ===========================================================================
SYSTEM = "Hệ thống K8s-Hub"


def arc(u, who, names, cys, radius, h=36):
    """Use cases of one actor with their near tips on a circle round the actor's hand, so that no
    association crosses another use case (the actor sits left or right of them)."""
    d = u.d
    ax = d.center(who)[0]
    side = "r" if ax < 400 else "l"
    hx, hy = hand(d, who, side)
    keys = []
    for item, cy in zip(names, cys):
        name, ext = item if isinstance(item, tuple) else (item, 0)
        w = round(max(120, text_width(name) + 30)) + (40 if ext else 0)
        hh = h + 16 * ext + (4 if ext else 0)
        off = math.sqrt(radius ** 2 - (cy - hy) ** 2)
        x = hx + off if side == "r" else hx - off - w
        key = f"{who}{len(keys)}"
        u.case(key, name, x, cy - hh / 2, w, hh, ext=ext)
        u.assoc(who, key, [(hx, hy), (x if side == "r" else x + w, cy)])
        keys.append(key)
    return keys


def bc30():
    u = UC("30-uc-tong-quan", "BC 30 - Use case tổng quan", SYSTEM, (125, 22, 805, 545))
    d = u.d
    u.actor("user", "Người dùng", 35, 274)
    u.actor("eng", "Kỹ sư", 965, 126)
    u.actor("adm", "Quản trị viên", 965, 330)
    u.actor("am", "Alertmanager", 965, 452)
    left = ["Đăng ký tài khoản", "Đăng nhập, đăng xuất", "Quản lý tài khoản cá nhân", "Quản lý hội thoại",
            "Tra cứu cụm qua hội thoại", "Đề xuất thay đổi tài nguyên", "Theo dõi phiếu đề xuất", "Đề xuất hoàn tác",
            "Yêu cầu chẩn đoán", "Xem kết quả chẩn đoán", "Xem kỹ năng, chạy thử công cụ"]
    arc(u, "user", left, [76 + 44 * i for i in range(11)], 285)
    arc(u, "eng", ["Phê duyệt, từ chối thay đổi", "Xác minh lại thay đổi", "Đánh giá giả thuyết", "Quản lý kỹ năng",
                   "Quản lý công cụ và MCP"], [60 + 44 * i for i in range(5)], 190)
    arc(u, "adm", ["Quản lý người dùng", "Cấu hình hệ thống"], [330, 374], 175)
    arc(u, "am", ["Gửi cảnh báo"], [474], 175)
    # Kỹ sư has every function of Người dùng, Quản trị viên every function of Kỹ sư (app/api/deps.py has_role).
    u.general("eng", "user", [(50, 274), (50, 8), (980, 8), (980, 126)])
    u.general("adm", "eng", [(980, 205), (980, 330)])
    return d


def bc31():
    u = UC("31-uc-hoi-thoai", "BC 31 - UC Tra cứu cụm qua hội thoại", SYSTEM, (110, 10, 530, 290))
    u.actor("user", "Người dùng", 25, 72)
    u.case("send", "Gửi câu hỏi", 150, 52, 210, ext=2)
    u.case("model", "Chọn mô hình ngôn ngữ", 425, 40)
    u.case("stop", "Dừng phản hồi", 440, 120)
    u.case("thread", "Chọn hoặc tạo hội thoại", 410, 220)
    u.case("manage", "Xóa hội thoại", 160, 222)
    u.assoc("user", "send")
    u.assoc("user", "manage")
    u.extend("send", "model", "Chọn mô hình")
    u.extend("send", "stop", "Dừng phản hồi")
    u.include("send", "thread")
    return u.d


def bc32():
    u = UC("32-uc-de-xuat", "BC 32 - UC Đề xuất thay đổi tài nguyên", SYSTEM, (110, 10, 560, 270))
    u.actor("user", "Người dùng", 25, 105)
    names = ["Yêu cầu thay đổi qua hội thoại", "Đề xuất bản sửa từ chẩn đoán", "Đề xuất hoàn tác", "Theo dõi phiếu đề xuất"]
    for i, name in enumerate(names):
        w = round(max(120, text_width(name) + 34))
        u.case(f"c{i}", name, 275 - w / 2, 42 + i * 56, w)
        u.assoc("user", f"c{i}")
    u.case("make", "Tạo phiếu đề xuất", 490, 98)
    for i in range(3):
        u.include(f"c{i}", "make")
    return u.d


def bc33():
    u = UC("33-uc-phe-duyet", "BC 33 - UC Phê duyệt và thực thi thay đổi", SYSTEM, (110, 10, 540, 270))
    u.actor("eng", "Kỹ sư", 25, 100)
    u.case("list", "Xem danh sách phê duyệt", 140, 40)
    u.case("approve", "Phê duyệt thay đổi", 150, 108, 190, ext=1)
    u.case("reject", "Từ chối thay đổi", 160, 205)
    u.case("detail", "Xem chi tiết và diff", 455, 170)
    u.case("verify", "Xác minh lại thay đổi", 445, 52)
    for k in ("list", "approve", "reject"):
        u.assoc("eng", k)
    u.include("approve", "detail")
    u.include("reject", "detail")
    u.extend("approve", "verify", "Xác minh lại")
    return u.d


def bc34():
    u = UC("34-uc-chan-doan", "BC 34 - UC Chẩn đoán nguyên nhân gốc", SYSTEM, (110, 10, 490, 320))
    d = u.d
    u.actor("user", "Người dùng", 25, 62)
    u.actor("eng", "Kỹ sư", 25, 232)
    u.actor("am", "Alertmanager", 630, 238)
    u.case("ask", "Yêu cầu chẩn đoán", 140, 40)
    u.case("view", "Xem kết quả chẩn đoán", 135, 112, 210, ext=3)
    u.case("feedback", "Đánh giá giả thuyết", 145, 250)
    u.case("chat", "Hỏi tiếp trong hội thoại", 405, 40)
    u.case("fix", "Đề xuất bản sửa", 425, 108)
    u.case("report", "Viết lại báo cáo", 425, 176)
    u.case("alert", "Gửi cảnh báo", 440, 258)
    u.assoc("user", "ask")
    u.assoc("user", "view")
    u.assoc("eng", "feedback")
    u.assoc("am", "alert")
    u.extend("view", "chat", "Hỏi tiếp")
    u.extend("view", "fix", "Đề xuất bản sửa")
    u.extend("view", "report", "Viết lại báo cáo")
    u.general("eng", "user", [(40, 139), (40, 232)])
    return d


def bc35():
    u = UC("35-uc-ky-nang", "BC 35 - UC Quản lý kỹ năng và công cụ", SYSTEM, (110, 10, 580, 380))
    u.actor("eng", "Kỹ sư", 25, 172)
    k = arc(u, "eng", ["Tạo kỹ năng", "Nhập kỹ năng từ tệp zip", "Sửa tệp kỹ năng", "Chạy kịch bản kỹ năng",
                       "Thêm công cụ tùy chỉnh", "Kết nối máy chủ MCP", "Bật, tắt công cụ"],
            [52 + 48 * i for i in range(7)], 240)
    u.case("check", "Kiểm tra nội dung kỹ năng", 485, 84)
    u.case("sandbox", "Chạy trong sandbox", 505, 178)
    u.case("refresh", "Lấy danh sách công cụ", 495, 274)
    for i in range(3):
        u.include(k[i], "check")
    u.include(k[3], "sandbox")
    u.include(k[5], "refresh")
    return u.d


def bc36():
    u = UC("36-uc-quan-tri", "BC 36 - UC Quản trị người dùng và cấu hình", SYSTEM, (110, 10, 590, 330))
    u.actor("adm", "Quản trị viên", 25, 150)
    k = arc(u, "adm", ["Tạo tài khoản", "Đổi vai trò, khóa tài khoản", "Đặt lại mật khẩu", ("Cập nhật cấu hình", 1),
                       "Xem lịch sử cấu hình", "Kiểm tra kết nối tích hợp"], [52, 100, 148, 202, 256, 304], 235)
    u.case("restore", "Khôi phục giá trị gốc", 525, 182)
    u.extend(k[3], "restore", "Khôi phục")
    return u.d


# ===========================================================================
# BC 37-40 - Activity diagrams in swimlanes
# ===========================================================================
def dia(cx, cy):
    """The four vertices of a 26 px decision diamond."""
    return {"t": (cx, cy - 13), "b": (cx, cy + 13), "l": (cx - 13, cy), "r": (cx + 13, cy)}


def bc37():
    a = Act("37-hd-hoi-thoai", "BC 37 - HĐ Tra cứu cụm qua hội thoại",
            [("Người dùng", 190), ("Hệ thống", 290), ("Mô hình ngôn ngữ", 170)], 600)
    E_ = a.edge
    a.start("s", 0, 105, 45)
    a.action("a1", 0, "Nhập câu hỏi", 105, 88)
    a.action("a2", 0, "Gửi câu hỏi", 105, 148)
    a.action("a3", 1, "Kiểm tra quyền,\nnhà cung cấp", 345, 141)
    a.decision("d1", 1, 345, 225, "Hợp lệ?")
    a.action("a4", 1, "Trả lỗi", 255, 268, w=90)
    a.action("a5", 0, "Nhận thông báo lỗi", 105, 268)
    a.end("e1", 0, 105, 330)
    a.action("a6", 1, "Lưu câu hỏi,\nmở luồng SSE", 420, 268)
    a.action("a7", 1, "Gửi ngữ cảnh\ntới mô hình", 420, 342)
    a.action("a8", 2, "Sinh nội dung hoặc\nyêu cầu công cụ", 575, 342)
    a.decision("d2", 2, 575, 440, "Gọi công cụ?", qbox=(585, 452))
    a.action("a9", 1, "Kiểm tra và\ngọi công cụ đọc", 420, 417)
    a.action("a10", 1, "Phát câu trả lời,\nlưu kết quả", 345, 497)
    a.action("a11", 0, "Xem câu trả lời", 105, 504)
    a.end("e2", 0, 105, 565)
    D1, D2 = dia(345, 225), dia(575, 440)
    a.flow("s", "a1", [(105, 65), E_("a1", "t")])
    a.flow("a1", "a2", [E_("a1", "b"), E_("a2", "t")])
    a.flow("a2", "a3", [E_("a2", "r", 164), E_("a3", "l", 164)])
    a.flow("a3", "d1", [E_("a3", "b"), D1["t"]])
    a.flow("d1", "a4", [D1["l"], (255, 225), E_("a4", "t")], "Không", (270, 206))
    a.flow("a4", "a5", [E_("a4", "l", 284), E_("a5", "r", 284)])
    a.flow("a5", "e1", [E_("a5", "b"), (105, 330)])
    a.flow("d1", "a6", [D1["r"], (420, 225), E_("a6", "t")], "Có", (382, 206))
    a.flow("a6", "a7", [E_("a6", "b"), E_("a7", "t")])
    a.flow("a7", "a8", [E_("a7", "r", 365), E_("a8", "l", 365)])
    a.flow("a8", "d2", [E_("a8", "b"), D2["t"]])
    a.flow("d2", "a9", [D2["l"], E_("a9", "r", 440)], "Có", (508, 421))
    a.flow("a9", "a7", [E_("a9", "t"), E_("a7", "b")])
    a.flow("d2", "a10", [D2["b"], (575, 520), E_("a10", "r", 520)], "Không", (528, 490))
    a.flow("a10", "a11", [E_("a10", "l", 520), E_("a11", "r", 520)])
    a.flow("a11", "e2", [E_("a11", "b"), (105, 565)])
    return a.finish()


def bc38():
    a = Act("38-hd-phe-duyet", "BC 38 - HĐ Đề xuất và phê duyệt thay đổi",
            [("Người dùng", 170), ("Hệ thống", 300), ("Kỹ sư", 170)], 620)
    E_ = a.edge
    a.start("s", 0, 95, 45)
    a.action("a1", 0, "Yêu cầu thay đổi\nqua hội thoại", 95, 85)
    a.action("a2", 1, "Lập kế hoạch,\nkiểm tra phạm vi", 330, 85)
    a.action("a3", 1, "Chạy thử dry-run", 330, 158)
    a.decision("d1", 1, 330, 230, "Dry-run đạt?", qbox=(262, 240))
    a.action("a4", 1, "Báo lý do\ntừ chối", 250, 268, w=100)
    a.action("a5", 0, "Nhận thông báo", 95, 275)
    a.end("e1", 0, 95, 335)
    a.action("a6", 1, "Lưu phiếu\nchờ duyệt", 410, 268, w=110)
    a.action("a7", 2, "Xem diff và\nquyết định", 565, 268)
    a.decision("d2", 2, 565, 350, "Phê duyệt?", qbox=(574, 316))
    a.action("a8", 1, "Ghi executing,\nthực thi trên cụm", 300, 327)
    a.action("a9", 1, "Xác minh,\nghi kết quả", 300, 400)
    a.action("a10", 2, "Nhập lý do\ntừ chối", 565, 392)
    a.action("a11", 1, "Ghi rejected", 420, 455, w=110)
    a.decision("m", 1, 300, 520)
    a.action("a12", 0, "Xem kết quả\ntrong hội thoại", 95, 497)
    a.end("e2", 0, 95, 572)
    D1, D2, M = dia(330, 230), dia(565, 350), dia(300, 520)
    a.flow("s", "a1", [(95, 65), E_("a1", "t")])
    a.flow("a1", "a2", [E_("a1", "r", 108), E_("a2", "l", 108)])
    a.flow("a2", "a3", [E_("a2", "b"), E_("a3", "t")])
    a.flow("a3", "d1", [E_("a3", "b"), D1["t"]])
    a.flow("d1", "a4", [D1["l"], (250, 230), E_("a4", "t")], "Không", (262, 211))
    a.flow("a4", "a5", [E_("a4", "l", 291), E_("a5", "r", 291)])
    a.flow("a5", "e1", [E_("a5", "b"), (95, 335)])
    a.flow("d1", "a6", [D1["r"], (410, 230), E_("a6", "t")], "Có", (368, 211))
    a.flow("a6", "a7", [E_("a6", "r", 291), E_("a7", "l", 291)])
    a.flow("a7", "d2", [E_("a7", "b"), D2["t"]])
    a.flow("d2", "a8", [D2["l"], E_("a8", "r", 350)], "Có", (500, 331))
    a.flow("a8", "a9", [E_("a8", "b"), E_("a9", "t")])
    a.flow("d2", "a10", [D2["b"], E_("a10", "t")], "Không", (570, 368))
    a.flow("a10", "a11", [E_("a10", "b"), (565, 471), E_("a11", "r", 471)])
    a.flow("a9", "m", [E_("a9", "b"), M["t"]])
    a.flow("a11", "m", [E_("a11", "b"), (420, 520), M["r"]])
    a.flow("m", "a12", [M["l"], E_("a12", "r", 520)])
    a.flow("a12", "e2", [E_("a12", "b"), (95, 572)])
    return a.finish()


def bc39():
    a = Act("39-hd-chan-doan", "BC 39 - HĐ Chẩn đoán nguyên nhân gốc",
            [("Người dùng", 170), ("Hệ thống", 340), ("Alertmanager", 140)], 820)
    E_ = a.edge
    a.start("s1", 0, 95, 45)
    a.action("a1", 0, "Chọn namespace,\nđối tượng, cửa sổ", 95, 80)
    a.action("a2", 0, "Gửi yêu cầu\nchẩn đoán", 95, 150)
    a.start("s2", 2, 590, 45)
    a.action("b1", 2, "Gửi cảnh báo\nqua webhook", 590, 80)
    a.action("c1", 1, "Kiểm tra\nđầu vào", 270, 150, w=110)
    a.action("c2", 1, "Xác thực token,\nlọc cảnh báo trùng", 425, 80)
    a.decision("m1", 1, 350, 232)
    a.action("c3", 1, "Tạo lượt chẩn đoán", 350, 262)
    a.action("c4", 1, "Thu thập snapshot,\nsự kiện, telemetry", 350, 318)
    a.action("c5", 1, "Phát hiện bất thường,\nxếp hạng giả thuyết", 350, 388)
    a.decision("d1", 1, 350, 470, "Phân tích thành công?", qbox=(368, 452))
    a.action("c6", 1, "Ghi failed", 230, 500, w=80)
    a.action("c7", 1, "Lưu giả thuyết,\ncompleted", 350, 506, w=140)
    a.decision("d2", 1, 350, 590, "Cần báo cáo?", qbox=(368, 600))
    a.action("c8", 1, "Viết báo cáo AI,\nkiểm chứng", 445, 615, w=130)
    a.decision("d3", 1, 445, 695, "Có bản sửa hợp lệ?", qbox=(318, 664))
    a.action("c9", 2, "Tự tạo phiếu\nđề xuất", 590, 672, w=112)
    a.decision("m2", 1, 300, 745)
    a.action("a3", 0, "Xem kết quả\nchẩn đoán", 95, 722)
    a.end("e", 0, 95, 795)
    M1, D1, D2, D3, M2 = dia(350, 232), dia(350, 470), dia(350, 590), dia(445, 695), dia(300, 745)
    a.flow("s1", "a1", [(95, 65), E_("a1", "t")])
    a.flow("a1", "a2", [E_("a1", "b"), E_("a2", "t")])
    a.flow("s2", "b1", [(590, 65), E_("b1", "t")])
    a.flow("a2", "c1", [E_("a2", "r", 173), E_("c1", "l", 173)])
    a.flow("b1", "c2", [E_("b1", "l", 103), E_("c2", "r", 103)])
    a.flow("c1", "m1", [E_("c1", "b"), (270, 232), M1["l"]])
    a.flow("c2", "m1", [E_("c2", "b"), (425, 232), M1["r"]])
    a.flow("m1", "c3", [M1["b"], E_("c3", "t")])
    a.flow("c3", "c4", [E_("c3", "b"), E_("c4", "t")])
    a.flow("c4", "c5", [E_("c4", "b"), E_("c5", "t")])
    a.flow("c5", "d1", [E_("c5", "b"), D1["t"]])
    a.flow("d1", "c6", [D1["l"], (230, 470), E_("c6", "t")], "Không", (250, 451))
    a.flow("d1", "c7", [D1["b"], E_("c7", "t")], "Có", (330, 483))
    a.flow("c7", "d2", [E_("c7", "b"), D2["t"]])
    a.flow("d2", "c8", [D2["r"], (445, 590), E_("c8", "t")], "Có", (398, 571))
    a.flow("c8", "d3", [E_("c8", "b"), D3["t"]])
    a.flow("d3", "c9", [D3["r"], E_("c9", "l", 695)], "Có", (476, 676))
    a.flow("c9", "m2", [E_("c9", "b"), (590, 772), (300, 772), M2["b"]])
    a.flow("d3", "m2", [D3["b"], (445, 745), M2["r"]], "Không", (450, 712))
    a.flow("d2", "m2", [D2["l"], (300, 590), M2["t"]], "Không", (296, 571))
    a.flow("c6", "a3", [E_("c6", "l", 516), (95, 516), E_("a3", "t")])
    a.flow("m2", "a3", [M2["l"], E_("a3", "r", 745)])
    a.flow("a3", "e", [E_("a3", "b"), (95, 795)])
    return a.finish()


def bc40():
    a = Act("40-hd-ky-nang", "BC 40 - HĐ Chạy kịch bản kỹ năng",
            [("Kỹ sư", 190), ("Hệ thống", 270), ("Sandbox", 180)], 530)
    E_ = a.edge
    a.start("s", 0, 105, 45)
    a.action("a1", 0, "Mở trang kỹ năng", 105, 82)
    a.action("a2", 0, "Chọn script,\nnhập tham số", 105, 140)
    a.action("a3", 0, "Gửi yêu cầu chạy", 105, 212)
    a.action("b1", 1, "Kiểm tra quyền,\nscript và tham số", 335, 205)
    a.decision("d1", 1, 335, 290, "Hợp lệ?")
    a.action("b2", 1, "Trả lỗi", 255, 322, w=90)
    a.action("a4", 0, "Nhận thông báo lỗi", 105, 322)
    a.end("e1", 0, 105, 382)
    a.action("c1", 2, "Chạy script\ntrong sandbox", 560, 322)
    a.action("b3", 1, "Lưu lượt chạy: đầu ra,\nmã thoát, thời gian", 370, 425)
    a.action("a5", 0, "Xem đầu ra\nvà mã thoát", 105, 425)
    a.end("e2", 0, 105, 496)
    D1 = dia(335, 290)
    a.flow("s", "a1", [(105, 65), E_("a1", "t")])
    a.flow("a1", "a2", [E_("a1", "b"), E_("a2", "t")])
    a.flow("a2", "a3", [E_("a2", "b"), E_("a3", "t")])
    a.flow("a3", "b1", [E_("a3", "r", 228), E_("b1", "l", 228)])
    a.flow("b1", "d1", [E_("b1", "b"), D1["t"]])
    a.flow("d1", "b2", [D1["l"], (255, 290), E_("b2", "t")], "Không", (262, 271))
    a.flow("b2", "a4", [E_("b2", "l", 338), E_("a4", "r", 338)])
    a.flow("a4", "e1", [E_("a4", "b"), (105, 382)])
    a.flow("d1", "c1", [D1["r"], (560, 290), E_("c1", "t")], "Có", (480, 271))
    a.flow("c1", "b3", [E_("c1", "b"), (560, 448), E_("b3", "r", 448)])
    a.flow("b3", "a5", [E_("b3", "l", 448), E_("a5", "r", 448)])
    a.flow("a5", "e2", [E_("a5", "b"), (105, 496)])
    return a.finish()


# ===========================================================================
# BC 41 - Analysis class diagram
# ===========================================================================
def bc41():
    d = Diagram(P, "41-lop-phan-tich", "BC 41 - Sơ đồ lớp pha phân tích", "ClassDiagram")
    cls(d, "role", "Role", 150, 10, enum=["admin", "engineer", "user"])
    cls(d, "user", "User", 330, 10, ["id: UUID", "email: String", "display_name: String", "role: Role",
                                    "is_active: Boolean", "last_login_at: DateTime"], w=200)
    cls(d, "mst", "MessageStatus", 625, 10, enum=["streaming", "complete", "error"])
    cls(d, "skill", "SkillRecord", 850, 10, ["name: String", "source: String", "enabled: Boolean"], w=150)
    cls(d, "sfile", "SkillFile", 850, 160, ["path: String", "content: Bytes"], w=150)
    cls(d, "run", "RcaRun", 10, 190, ["trigger: String", "namespace: String", "window_start: DateTime",
                                     "window_end: DateTime", "status: RcaStatus", "report_status: ReportStatus",
                                     "graph: JSON", "report: JSON"], w=225)
    cls(d, "thread", "ChatThread", 330, 190, ["id: UUID", "title: String", "cluster: String", "archived: Boolean",
                                             "last_message_at: DateTime"], w=200)
    cls(d, "msg", "Message", 625, 190, ["role: String", "content: Text", "position: Integer",
                                       "status: MessageStatus", "trace_id: String"], w=190)
    cls(d, "appr", "Approval", 330, 375, ["kind: String", "namespace: String", "target: String", "plan: JSON",
                                         "diff: Text", "status: ApprovalStatus", "expires_at: DateTime",
                                         "verify_ok: Boolean"], w=200)
    cls(d, "tc", "ToolCall", 625, 375, ["call_id: String", "name: String", "args: JSON", "result: Text",
                                       "status: String", "duration_ms: Integer"], w=190)
    cls(d, "hyp", "RcaHypothesis", 10, 430, ["rank: Integer", "score: Float", "chain: JSON", "verdict: String",
                                            "feedback: String"], w=170)
    cls(d, "ast", "ApprovalStatus", 850, 330, enum=["pending", "executing", "executed", "failed", "rejected", "expired"])
    cls(d, "rst", "RcaStatus", 200, 560, enum=["pending", "running", "completed", "failed"])
    cls(d, "rpt", "ReportStatus", 625, 560, enum=["none", "running", "done", "failed"])
    pt = lambda k, s, at=None: edge(d, k, s, at)  # noqa: E731
    one, many, opt, whole = ("1", "None"), ("0..*", "None"), ("0..1", "None"), ("1", "Composited")

    def A(a, b, pts, name="", ends=None, label=None):
        if name and label is None:
            label = mid_label(pts[0], pts[-1], name, above=False)
        d.link("Association", a, b, pts, name, ends=ends, label=label)

    ub, tb = d.box("user"), d.box("thread")
    A("user", "thread", [pt("user", "b", 430), pt("thread", "t", 430)], "sở hữu", (one, many), (436, 150))
    A("user", "run", [pt("user", "l", 110), (150, 110), pt("run", "t", 150)], "yêu cầu", (opt, many), (156, 150))
    A("thread", "msg", [pt("thread", "r", 240), pt("msg", "l", 240)], "", (whole, many))
    A("msg", "tc", [pt("msg", "b", 720), pt("tc", "t", 720)], "", (whole, many))
    A("run", "thread", [pt("run", "r", 240), pt("thread", "l", 240)], "ngữ cảnh", (opt, many), (247, 244))
    A("thread", "appr", [pt("thread", "b", 400), pt("appr", "t", 400)], "phát sinh", (opt, many), (406, 330))
    A("tc", "appr", [pt("tc", "l", 430), pt("appr", "r", 430)], "dẫn tới", (many, opt), (550, 434))
    A("run", "hyp", [pt("run", "b", 90), pt("hyp", "t", 90)], "", (whole, many))
    A("run", "appr", [pt("run", "b", 200), (200, 470), pt("appr", "l", 470)], "bản sửa", (many, opt), (206, 474))
    ab = d.box("appr")
    y2 = ab[1] + ab[3]
    A("appr", "appr", [(360, y2), (360, y2 + 34), (480, y2 + 34), (480, y2)], "hoàn tác của", (many, opt),
      (372, y2 + 37))
    A("skill", "sfile", [pt("skill", "b", 925), pt("sfile", "t", 925)], "", (whole, many))
    return d


# ===========================================================================
# BC 42-45 - Sequence diagrams (robustness lifelines, nested numbers)
# ===========================================================================
def bc42():
    s = RSeq("42-tt-hoi-thoai", "BC 42 - TT Tra cứu cụm qua hội thoại",
             [("u", "actor", "Người dùng", 45), ("w", "boundary", "Web", 175), ("s", "control", "Hệ thống", 320),
              ("l", "boundary", "Mô hình LLM", 465), ("db", "entity", "Cơ sở dữ liệu", 590)], 720)
    A, M, S = s.act, s.msg, s.selfmsg
    A("u1", "u", 80, 702)
    A("w1", "w", 85, 694)
    A("s1", "s", 117, 690)
    A("s2", "s", 149, 170, 1)
    A("d1", "db", 314, 332)
    A("l1", "l", 346, 382)
    A("s3", "s", 454, 475, 1)
    A("l2", "l", 494, 530)
    A("d2", "db", 652, 670)
    M("u1", "w1", 85, "Gửi câu hỏi", "1")
    M("w1", "s1", 117, "Gửi yêu cầu", "1.1")
    S("s1", "s2", 149, "Kiểm tra quyền", "1.1.1")
    e = [M("s1", "w1", 220, "Trả lỗi 4xx", "1.2", ret=True),
         M("w1", "u1", 252, "Hiển thị lỗi", "1.3", ret=True)]
    ok = [M("s1", "d1", 314, "Lưu câu hỏi, tin nhắn chờ", "1.1.2"),
          M("s1", "l1", 346, "Gửi ngữ cảnh", "1.1.3"),
          M("l1", "s1", 378, "Phản hồi", "1.1.4", ret=True)]
    lp = [S("s1", "s3", 454, "Chạy công cụ đọc cụm", "1.1.5"),
          M("s1", "l2", 494, "Kết quả công cụ", "1.1.6"),
          M("l2", "s1", 526, "Phản hồi", "1.1.7", ret=True)]
    ok2 = [M("s1", "w1", 588, "Phát sự kiện SSE", "1.2", ret=True),
           M("w1", "u1", 620, "Hiển thị trả lời", "1.3", ret=True),
           M("s1", "d2", 652, "Lưu câu trả lời, ToolCall", "1.1.8"),
           M("s1", "w1", 684, "Gửi sự kiện done", "1.4", ret=True)]
    s.frag("loop", "loop", 250, 545, [(394, 548, "Phản hồi có yêu cầu công cụ", lp)], ["s", "l"])
    s.frag("alt", "alt", 12, 655, [(180, 274, "Không hợp lệ", e), (274, 706, "Hợp lệ", ok + lp + ok2)],
           ["u", "w", "s", "l", "db"])
    return s.d


def bc43():
    s = RSeq("43-tt-de-xuat", "BC 43 - TT Đề xuất thay đổi tài nguyên",
             [("u", "actor", "Người dùng", 45), ("w", "boundary", "Web", 175), ("s", "control", "Hệ thống", 320),
              ("k", "boundary", "Kubernetes API", 470), ("db", "entity", "Cơ sở dữ liệu", 600)], 770)
    A, M, S = s.act, s.msg, s.selfmsg
    A("u1", "u", 80, 750)
    A("w1", "w", 85, 740)
    A("s1", "s", 117, 735)
    A("s2", "s", 149, 170, 1)
    A("s3", "s", 189, 210, 1)
    A("k1", "k", 376, 412)
    A("d1", "db", 530, 548)
    A("s4", "s", 610, 631, 1)
    M("u1", "w1", 85, "Yêu cầu thay đổi", "1")
    M("w1", "s1", 117, "Gửi yêu cầu", "1.1")
    S("s1", "s2", 149, "Gọi công cụ ghi", "1.1.1")
    S("s1", "s3", 189, "Lập kế hoạch, kiểm tra", "1.1.2")
    r1 = [M("s1", "w1", 282, "Trả lời kèm lý do", "1.2", ret=True),
          M("w1", "u1", 314, "Hiển thị lý do", "1.3", ret=True)]
    ok = [M("s1", "k1", 376, "Chạy thử dry-run", "1.1.3"),
          M("k1", "s1", 408, "Kết quả, diff", "1.1.4", ret=True)]
    r2 = [M("s1", "w1", 468, "Báo dry-run lỗi", "1.2", ret=True)]
    save = [M("s1", "d1", 530, "Lưu phiếu pending", "1.1.5")]
    auto = [S("s1", "s4", 610, "Thực thi ngay", "1.1.6")]
    tail = [M("s1", "w1", 688, "Thẻ phê duyệt", "1.2", ret=True),
            M("w1", "u1", 720, "Hiển thị thẻ", "1.3", ret=True)]
    s.frag("opt", "opt", 250, 455, [(550, 648, "auto, kỹ sư, không cờ rủi ro", auto)], ["s"])
    s.frag("alt2", "alt", 30, 660, [(428, 490, "Dry-run lỗi", r2), (490, 742, "Dry-run đạt", save + auto + tail)],
           ["u", "w", "s", "k", "db"])
    s.frag("alt1", "alt", 12, 672, [(222, 336, "read_only hoặc ngoài phạm vi", r1),
                                    (336, 756, "Được phép", ok + r2 + save + auto + tail)], ["u", "w", "s", "k", "db"])
    return s.d


def bc44():
    s = RSeq("44-tt-phe-duyet", "BC 44 - TT Phê duyệt và thực thi thay đổi",
             [("e", "actor", "Kỹ sư", 45), ("w", "boundary", "Web", 175), ("s", "control", "Hệ thống", 320),
              ("k", "boundary", "Kubernetes API", 475), ("db", "entity", "Cơ sở dữ liệu", 605)], 780)
    A, M, S = s.act, s.msg, s.selfmsg
    A("e1", "e", 80, 770)
    A("w1", "w", 85, 755)
    A("s1", "s", 117, 750)
    A("s2", "s", 149, 170, 1)
    A("d1", "db", 189, 225)
    A("d2", "db", 374, 392)
    A("k1", "k", 406, 474)
    A("k2", "k", 550, 586)
    A("d3", "db", 644, 680)
    M("e1", "w1", 85, "Bấm Phê duyệt", "1")
    M("w1", "s1", 117, "Gửi yêu cầu duyệt", "1.1")
    S("s1", "s2", 149, "Kiểm tra vai trò", "1.1.1")
    M("s1", "d1", 189, "Đọc phiếu, đánh dấu hết hạn", "1.1.2")
    M("s1", "d1", 221, "Khóa phiếu, đọc lại", "1.1.3")
    e = [M("s1", "w1", 280, "Trả lỗi 409", "1.2", ret=True),
         M("w1", "e1", 312, "Hiển thị lỗi", "1.3", ret=True)]
    ok = [M("s1", "d2", 374, "Ghi executing", "1.1.4"),
          M("s1", "k1", 406, "Chụp trạng thái", "1.1.5"),
          M("s1", "k1", 438, "Thực thi kế hoạch", "1.1.6"),
          M("k1", "s1", 470, "Kết quả", "1.1.7", ret=True)]
    vf = [M("s1", "k2", 550, "Xác minh rollout", "1.1.8"),
          M("k2", "s1", 582, "verify_ok", "1.1.9", ret=True)]
    tail = [M("s1", "d3", 644, "Ghi executed / failed", "1.1.10"),
            M("s1", "d3", 676, "Ghi chú vào hội thoại", "1.1.11"),
            M("s1", "w1", 708, "Phiếu đã cập nhật", "1.2", ret=True),
            M("w1", "e1", 740, "Hiển thị kết quả", "1.3", ret=True)]
    s.frag("opt", "opt", 250, 545, [(490, 604, "Thực thi thành công", vf)], ["s", "k"])
    s.frag("alt", "alt", 12, 670, [(240, 334, "Không còn pending", e), (334, 762, "pending", ok + vf + tail)],
           ["e", "w", "s", "k", "db"])
    return s.d


def bc45():
    s = RSeq("45-tt-chan-doan", "BC 45 - TT Chẩn đoán nguyên nhân gốc",
             [("u", "actor", "Người dùng", 45), ("w", "boundary", "Web", 175), ("s", "control", "Hệ thống", 305),
              ("o", "boundary", "Nguồn quan sát", 440), ("l", "boundary", "Mô hình LLM", 548),
              ("db", "entity", "Cơ sở dữ liệu", 660)], 925)
    A, M, S = s.act, s.msg, s.selfmsg
    A("u1", "u", 80, 912)
    A("w1", "w", 85, 900)
    A("s1", "s", 117, 640)
    A("s2", "s", 149, 170, 1)
    A("d1", "db", 314, 332)
    A("o1", "o", 378, 414)
    A("s3", "s", 442, 463, 1)
    A("d2", "db", 482, 500)
    A("l1", "l", 558, 594)
    A("d3", "db", 622, 640)
    A("s4", "s", 760, 830)
    A("d4", "db", 792, 810)
    M("u1", "w1", 85, "Chọn phạm vi, gửi", "1")
    M("w1", "s1", 117, "Tạo chẩn đoán", "1.1")
    S("s1", "s2", 149, "Kiểm tra đầu vào", "1.1.1")
    e = [M("s1", "w1", 220, "Trả lỗi 400", "1.2", ret=True),
         M("w1", "u1", 252, "Hiển thị lỗi", "1.3", ret=True)]
    ok = [M("s1", "d1", 314, "Tạo lượt pending", "1.1.2"),
          M("s1", "w1", 346, "202, mã lượt", "1.2", ret=True),
          M("s1", "o1", 378, "Lấy dữ liệu", "1.1.3"),
          M("o1", "s1", 410, "Dữ liệu", "1.1.4", ret=True),
          S("s1", "s3", 442, "Phát hiện, xếp hạng", "1.1.5"),
          M("s1", "d2", 482, "Lưu giả thuyết", "1.1.6")]
    rep = [M("s1", "l1", 558, "Kiểm chứng, viết báo cáo", "1.1.7"),
           M("l1", "s1", 590, "Báo cáo JSON", "1.1.8", ret=True),
           M("s1", "d3", 622, "Lưu báo cáo, tự đề xuất", "1.1.9")]
    view = [M("u1", "w1", 684, "Mở chi tiết", "2")]
    poll = [M("w1", "s4", 760, "Đọc lượt chẩn đoán", "2.1"),
            M("s4", "d4", 792, "Đọc lượt, giả thuyết", "2.1.1"),
            M("s4", "w1", 824, "Tiến độ, kết quả", "2.2", ret=True)]
    tail = [M("w1", "u1", 886, "Hiển thị kết quả", "2.3", ret=True)]
    s.frag("opt", "opt", 240, 700, [(502, 644, "Có yêu cầu báo cáo", rep)], ["s", "l", "db"])
    s.frag("loop", "loop", 100, 700, [(704, 846, "Mỗi 1,5 giây đến khi xong", poll)], ["w", "s", "db"])
    s.frag("alt", "alt", 12, 712, [(180, 274, "Đầu vào sai", e), (274, 908, "Hợp lệ", ok + rep + view + poll + tail)],
           ["u", "w", "s", "o", "l", "db"])
    return s.d


# ===========================================================================
# BC 46-48 - State diagrams
# ===========================================================================
def tr(d, a, b, pts, name="", label=None):
    d.link("Transition2", a, b, pts, name, label=label)


def bc46():
    d = Diagram(P, "46-st-phieu", "BC 46 - TTh Phiếu đề xuất thay đổi", "StateDiagram")
    d.shape("InitialPseudoState", "i", "", 30, 30, 20, 20)
    state(d, "pend", "pending", 150, 20, 120)
    state(d, "rej", "rejected", 430, 12, 120)
    state(d, "exp", "expired", 430, 100, 120)
    state(d, "exe", "executing", 150, 180, 120)
    state(d, "ok", "executed", 40, 320, 120)
    state(d, "fail", "failed", 260, 320, 120)
    for k, x, y in (("f1", 600, 21), ("f2", 600, 109), ("f3", 189, 420)):
        d.shape("FinalState2", k, "", x, y, 22, 22)
    tr(d, "i", "pend", [(50, 40), (150, 40)], "Lưu phiếu", (66, 20))
    tr(d, "pend", "rej", [(270, 32), (430, 32)], "Kỹ sư từ chối", (300, 12))
    tr(d, "pend", "exp", [(270, 52), (330, 52), (330, 120), (430, 120)], "Quá hạn khi đọc", (336, 82))
    tr(d, "pend", "exe", [(210, 60), (210, 180)], "Kỹ sư phê duyệt /\nchế độ auto", (216, 100))
    tr(d, "exe", "ok", [(180, 220), (100, 320)], "Thực thi thành công", (14, 258))
    tr(d, "exe", "fail", [(240, 220), (320, 320)], "Thực thi lỗi", (288, 258))
    tr(d, "ok", "ok", [(60, 360), (60, 392), (110, 392), (110, 360)], "Xác minh lại", (46, 394))
    tr(d, "rej", "f1", [(550, 32), (600, 32)])
    tr(d, "exp", "f2", [(550, 120), (600, 120)])
    tr(d, "ok", "f3", [(140, 360), (140, 431), (189, 431)])
    tr(d, "fail", "f3", [(280, 360), (280, 431), (211, 431)])
    return d


def bc47():
    d = Diagram(P, "47-st-chan-doan", "BC 47 - TTh Lượt chẩn đoán", "StateDiagram")
    d.shape("InitialPseudoState", "i", "", 20, 120, 20, 20)
    state(d, "pend", "pending", 110, 110, 110)
    state(d, "run", "running", 320, 110, 110)
    state(d, "done", "completed", 530, 30, 120)
    state(d, "fail", "failed", 530, 190, 120)
    d.shape("FinalState2", "f", "", 712, 119, 22, 22)
    tr(d, "i", "pend", [(40, 130), (110, 130)], "Tạo lượt", (46, 108))
    tr(d, "i", "run", [(30, 140), (30, 270), (375, 270), (375, 150)], "Bộ quét tạo lượt", (60, 273))
    tr(d, "pend", "run", [(220, 130), (320, 130)], "Tác vụ nền\nbắt đầu", (232, 94))
    tr(d, "run", "done", [(430, 120), (530, 55)], "Lưu kết quả", (448, 66))
    tr(d, "run", "fail", [(430, 140), (530, 205)], "Phân tích lỗi /\nkhởi động lại", (440, 176))
    tr(d, "pend", "fail", [(165, 150), (165, 225), (530, 225)], "Backend khởi động lại", (200, 228))
    tr(d, "done", "f", [(650, 50), (723, 50), (723, 119)])
    tr(d, "fail", "f", [(650, 210), (723, 210), (723, 141)])
    return d


def bc48():
    d = Diagram(P, "48-st-bao-cao", "BC 48 - TTh Báo cáo chẩn đoán", "StateDiagram")
    d.shape("InitialPseudoState", "i", "", 225, 10, 20, 20)
    state(d, "none", "none", 180, 60, 110)
    state(d, "run", "running", 180, 170, 110)
    state(d, "done", "done", 60, 300, 110)
    state(d, "fail", "failed", 300, 300, 110)
    tr(d, "i", "none", [(235, 30), (235, 60)], "Tạo lượt", (241, 34))
    tr(d, "none", "run", [(235, 100), (235, 170)], "Phân tích xong,\ncó yêu cầu báo cáo", (241, 116))
    tr(d, "run", "done", [(205, 210), (115, 300)], "Báo cáo hợp lệ", (60, 240))
    tr(d, "run", "fail", [(265, 210), (355, 300)], "Lỗi mô hình /\nkhởi động lại", (318, 236))
    tr(d, "done", "run", [(60, 320), (20, 320), (20, 190), (180, 190)], "Viết lại báo cáo", (28, 170))
    tr(d, "fail", "run", [(410, 320), (450, 320), (450, 190), (290, 190)], "Viết lại báo cáo", (330, 170))
    return d


# ===========================================================================
# BC 49-52 - Package diagrams
# ===========================================================================
PFONT = 11


def pkg(d, key, name, x, y, w, h, parent=None, align=None):
    d.shape("Package", key, name, x, y, w, h, parent=parent, own=bool(parent), fill=BLUE, font=PFONT, align=align)


def leaves(d, parent, names, x0, y0, cols, w, h=34, gx=10, gy=10):
    """Leaf packages in a grid inside `parent`; returns their keys."""
    keys = []
    for i, name in enumerate(names):
        k = f"{parent}/{name}"
        pkg(d, k, name, x0 + (i % cols) * (w + gx), y0 + (i // cols) * (h + gy), w, h, parent=parent)
        keys.append(k)
    return keys


def dep(d, a, b, pts):
    d.link("Dependency", a, b, pts, dashed=True)


def bc49():
    d = Diagram(P, "49-pk-tong-quan", "BC 49 - Package tổng quan", "PackageDiagram")
    pkg(d, "sys", "K8s-Hub", 10, 10, 625, 500)
    pkg(d, "fe", "frontend", 30, 50, 190, 440, parent="sys")
    pkg(d, "be", "backend", 250, 50, 365, 440, parent="sys")
    for name, y in (("app", 90), ("components", 185), ("hooks", 280), ("lib", 375)):
        pkg(d, name, name, 50, y, 150, 60, parent="fe")
    for name, x, y in (("api", 270, 90), ("schemas", 445, 90), ("services", 270, 185), ("core", 445, 185),
                       ("modules", 270, 280), ("db", 445, 280), ("integrations", 270, 375)):
        pkg(d, name, name, x, y, 150, 60, parent="be")
    dep(d, "app", "components", [(125, 150), (125, 185)])
    dep(d, "components", "hooks", [(125, 245), (125, 280)])
    dep(d, "hooks", "lib", [(125, 340), (125, 375)])
    dep(d, "lib", "api", [(200, 405), (236, 405), (236, 120), (270, 120)])
    dep(d, "api", "schemas", [(420, 120), (445, 120)])
    dep(d, "api", "services", [(345, 150), (345, 185)])
    dep(d, "api", "modules", [(300, 150), (300, 160), (258, 160), (258, 310), (270, 310)])
    dep(d, "services", "modules", [(380, 245), (380, 280)])
    dep(d, "services", "db", [(420, 230), (433, 230), (433, 300), (445, 300)])
    dep(d, "modules", "db", [(420, 322), (445, 322)])
    dep(d, "modules", "integrations", [(345, 340), (345, 375)])
    dep(d, "integrations", "core", [(420, 405), (600, 405), (600, 215), (595, 215)])
    return d


def bc50():
    d = Diagram(P, "50-pk-modules", "BC 50 - Package modules", "PackageDiagram")
    pkg(d, "m", "backend.modules", 10, 10, 980, 498, align=0)
    W, H, G = 98, 40, 8
    pkg(d, "rca", "rca", 30, 50, 336, 238, parent="m")
    leaves(d, "rca", ["pipeline", "triggers", "scanner", "snapshot", "detectors", "causality", "ranking", "report",
                      "remediation", "baro"], 45, 88, 3, W, H, 10, G)
    pkg(d, "nl", "nl_command", 386, 50, 336, 238, parent="m")
    leaves(d, "nl", ["agent", "planner", "guardrails", "dry_run", "executor", "verifier", "revert", "injection",
                     "intent"], 401, 88, 3, W, H, 10, G)
    pkg(d, "tools", "tools", 742, 50, 236, 238, parent="m")
    leaves(d, "tools", ["registry", "guard", "custom", "mcp", "builtin", "redact"], 757, 88, 2, W, H, 10, G)
    pkg(d, "obs", "observability", 30, 338, 336, 100, parent="m")
    leaves(d, "obs", ["tracing", "langfuse_client"], 45, 376, 2, 130, H)
    pkg(d, "skills", "skills", 386, 338, 336, 150, parent="m")
    leaves(d, "skills", ["store", "parser", "scripts", "agent_tools", "matching"], 401, 376, 3, W, H, 10, G)
    pkg(d, "sb", "sandbox", 742, 338, 236, 150, parent="m")
    leaves(d, "sb", ["base", "kubernetes", "local"], 757, 376, 2, W, H, 10, G)
    dep(d, "rca", "nl", [(366, 110), (386, 110)])
    dep(d, "nl", "tools", [(722, 110), (742, 110)])
    dep(d, "tools", "nl", [(742, 200), (722, 200)])
    dep(d, "rca", "tools", [(200, 50), (200, 36), (860, 36), (860, 50)])
    dep(d, "rca", "obs", [(198, 288), (198, 338)])
    dep(d, "nl", "skills", [(554, 288), (554, 338)])
    dep(d, "nl", "sb", [(700, 288), (700, 313), (790, 313), (790, 338)])
    dep(d, "tools", "sb", [(900, 288), (900, 338)])
    dep(d, "skills", "sb", [(722, 428), (742, 428)])
    return d


def bc51():
    d = Diagram(P, "51-pk-api-services", "BC 51 - Package api và services", "PackageDiagram")
    routers = ["auth", "users", "chat", "approvals", "skills", "tools", "settings", "rca", "health"]
    services = ["auth_service", "user_service", "thread_service", "approval_service", "skill_service", "tool_service",
                "settings_service"]
    pkg(d, "api", "api.v1", 10, 10, 170, 470)
    pkg(d, "svc", "services", 300, 10, 190, 380)
    for i, name in enumerate(routers):
        pkg(d, f"r{i}", name, 30, 50 + 46 * i, 130, 34, parent="api")
    for i, name in enumerate(services):
        pkg(d, f"s{i}", name, 320, 50 + 46 * i, 150, 34, parent="svc")
        dep(d, f"r{i}", f"s{i}", [(160, 67 + 46 * i), (320, 67 + 46 * i)])
    return d


def bc52():
    d = Diagram(P, "52-pk-frontend", "BC 52 - Package frontend", "PackageDiagram")
    pkg(d, "fe", "frontend/src", 10, 10, 620, 470, align=0)
    pkg(d, "app", "app", 30, 45, 580, 140, parent="fe")
    leaves(d, "app", ["login", "register", "(app)/chat", "(app)/approvals", "(app)/rca", "(app)/skills", "(app)/users",
                      "(app)/settings", "(app)/account", "api/backend"], 45, 82, 5, 104, 40, 10, 8)
    pkg(d, "comp", "components", 30, 215, 580, 140, parent="fe")
    leaves(d, "comp", ["auth", "layout", "chat", "approvals", "rca", "skills", "users", "settings", "account", "ui"],
           45, 252, 5, 104, 40, 10, 8)
    pkg(d, "hooks", "hooks", 30, 385, 270, 70, parent="fe")
    pkg(d, "lib", "lib", 340, 385, 270, 70, parent="fe")
    dep(d, "app", "comp", [(320, 185), (320, 215)])
    dep(d, "comp", "hooks", [(165, 355), (165, 385)])
    dep(d, "hooks", "lib", [(300, 420), (340, 420)])
    dep(d, "comp", "lib", [(475, 355), (475, 385)])
    return d


# ===========================================================================
# BC 55 - Chapter 3 (section 3.12): control of tool data and change proposals. Checked against app 731696c:
# nl_command/injection.py (guard: redact, scan + Prompt Guard, persist flags, wrap), approval_service.py
# (propose: plan digest, flags, request text; approve: re-checks), executor_main.py, Gatekeeper policy (huylm).
# ===========================================================================
def bc55():
    a = Act("55-hd-kiem-soat", "BC 55 - HĐ Kiểm soát dữ liệu công cụ và đề xuất thay đổi",
            [("Mô hình ngôn ngữ", 180), ("Hệ thống", 350), ("Kỹ sư", 170)], 890)
    E_ = a.edge
    a.start("s", 0, 100, 45)
    a.action("a1", 0, "Yêu cầu gọi\ncông cụ đọc", 100, 80)
    a.action("a2", 1, "Gọi công cụ trong\nphạm vi namespace", 300, 80)
    a.action("a3", 1, "Che giá trị nhạy cảm", 300, 150)
    a.action("a4", 1, "Quét bằng bộ mẫu\nvà Prompt Guard 2", 300, 206)
    a.decision("d1", 1, 300, 290, "Bị gắn cờ?", qbox=(220, 306))
    a.action("a5", 1, "Lưu cờ vào hội thoại,\ngửi cảnh báo", 450, 314)
    a.action("a6", 1, "Bọc dữ liệu untrusted,\nthêm thông báo nếu có cờ", 300, 384)
    a.action("a7", 0, "Đọc dữ liệu đã bọc,\nviết câu trả lời", 100, 384)
    a.decision("d2", 0, 100, 470, "Đề xuất\nthay đổi?", qbox=(24, 486))
    a.action("a8", 1, "Che và phát câu trả lời", 300, 454)
    a.end("e1", 1, 456, 459)
    a.action("a9", 1, "Kiểm tra kế hoạch,\nchạy thử dry-run", 300, 522)
    a.action("a10", 1, "Lưu phiếu kèm câu hỏi gốc,\ncờ rủi ro và mã băm", 300, 592)
    a.action("a11", 2, "Xem phiếu, cảnh báo\nvà bấm phê duyệt", 615, 592)
    a.decision("d3", 1, 450, 690, "Đạt các bước\nkiểm tra lại?", qbox=(334, 650))
    a.action("a12", 1, "Từ chối, yêu cầu\nđề xuất mới", 450, 740)
    a.end("e3", 1, 450, 814)
    a.action("a13", 1, "Executor thực thi,\nGatekeeper kiểm tra", 285, 714)
    a.action("a14", 1, "Xác minh,\nghi kết quả", 285, 790)
    a.end("e2", 1, 285, 862)
    D1, D2, D3 = dia(300, 290), dia(100, 470), dia(450, 690)
    a.flow("s", "a1", [(100, 65), E_("a1", "t")])
    a.flow("a1", "a2", [E_("a1", "r", 103), E_("a2", "l", 103)])
    a.flow("a2", "a3", [E_("a2", "b"), E_("a3", "t")])
    a.flow("a3", "a4", [E_("a3", "b"), E_("a4", "t")])
    a.flow("a4", "d1", [E_("a4", "b"), D1["t"]])
    a.flow("d1", "a5", [D1["r"], (450, 290), E_("a5", "t")], "Có", (380, 271))
    a.flow("d1", "a6", [D1["b"], E_("a6", "t")], "Không", (306, 330))
    a.flow("a5", "a6", [E_("a5", "b"), (450, 407), E_("a6", "r", 407)])
    a.flow("a6", "a7", [E_("a6", "l", 407), E_("a7", "r", 407)])
    a.flow("a7", "d2", [E_("a7", "b"), D2["t"]])
    a.flow("d2", "a8", [D2["r"], E_("a8", "l", 470)], "Không", (130, 452))
    a.flow("a8", "e1", [E_("a8", "r", 470), (445, 470)])
    a.flow("d2", "a9", [D2["b"], (100, 545), E_("a9", "l", 545)], "Có", (106, 505))
    a.flow("a9", "a10", [E_("a9", "b"), E_("a10", "t")])
    a.flow("a10", "a11", [E_("a10", "r", 615), E_("a11", "l", 615)])
    a.flow("a11", "d3", [E_("a11", "b"), (615, 690), D3["r"]])
    a.flow("d3", "a13", [D3["l"], (285, 690), E_("a13", "t")], "Có", (300, 694))
    a.flow("d3", "a12", [D3["b"], E_("a12", "t")], "Không", (457, 712))
    a.flow("a12", "e3", [E_("a12", "b"), (450, 814)])
    a.flow("a13", "a14", [E_("a13", "b"), E_("a14", "t")])
    a.flow("a14", "e2", [E_("a14", "b"), (285, 862)])
    return a.finish()


def bc56():
    """The RCA pipeline of Chapter 3: the ranking is the result, the LLM report an optional extra step."""
    a = Act("56-hd-pipeline-rca", "BC 56 - HĐ Pipeline phân tích nguyên nhân gốc",
            [("Người dùng, Alertmanager", 160), ("Pipeline RCA", 330), ("Mô hình ngôn ngữ", 210)], 800)
    E_ = a.edge
    a.start("s", 0, 90, 42)
    a.action("a1", 0, "Tạo lượt\nchẩn đoán", 90, 78)
    a.action("a2", 1, "Xác định phạm vi\nvà topology", 335, 78)
    a.action("a3", 1, "Chạy detector trên trạng thái,\nmetrics, log, trace, thay đổi", 335, 142)
    a.action("a4", 1, "Multi-source BARO\nxếp hạng dịch vụ", 335, 206)
    a.action("a5", 1, "Dựng đồ thị nhân quả\ntheo luật", 335, 270)
    a.action("a6", 1, "Xếp hạng bằng\nPersonalized PageRank", 335, 334)
    a.action("a7", 1, "Kết hợp với BARO,\ngiữ ba nguyên nhân đầu", 335, 398)
    a.action("a8", 1, "Lưu kết quả xếp hạng,\nlượt hoàn tất", 335, 462)
    a.decision("d1", 1, 335, 542, "Có yêu cầu\nbáo cáo AI?")
    a.end("e1", 1, 225, 531)
    a.action("a9", 2, "Kiểm chứng bằng tối đa\n4 lần gọi công cụ đọc", 605, 519)
    a.action("a10", 2, "Nhận định từng nguyên\nnhân, chọn nguyên nhân gốc", 605, 590)
    a.action("a11", 1, "Kiểm tra tham chiếu,\nlưu báo cáo", 335, 590)
    a.decision("d2", 1, 335, 672, "Đủ điều kiện\ntự đề xuất?", qbox=(228, 684))
    a.end("e2", 1, 430, 661)
    a.action("a12", 1, "Tạo phiếu chờ duyệt\ncho bản sửa", 335, 718)
    a.end("e3", 1, 335, 780)
    D1, D2 = dia(335, 542), dia(335, 672)
    a.flow("s", "a1", [(90, 62), E_("a1", "t")])
    a.flow("a1", "a2", [E_("a1", "r", 101), E_("a2", "l", 101)])
    for x, y in (("a2", "a3"), ("a3", "a4"), ("a4", "a5"), ("a5", "a6"), ("a6", "a7"), ("a7", "a8")):
        a.flow(x, y, [E_(x, "b"), E_(y, "t")])
    a.flow("a8", "d1", [E_("a8", "b"), D1["t"]])
    a.flow("d1", "a9", [D1["r"], E_("a9", "l", 542)], "Có", (360, 524))
    a.flow("d1", "e1", [D1["l"], (236, 542)], "Không", (252, 524))
    a.flow("a9", "a10", [E_("a9", "b"), E_("a10", "t")])
    a.flow("a10", "a11", [E_("a10", "l", 613), E_("a11", "r", 613)])
    a.flow("a11", "d2", [E_("a11", "b"), D2["t"]])
    a.flow("d2", "a12", [D2["b"], E_("a12", "t")], "Có", (341, 690))
    a.flow("d2", "e2", [D2["r"], (419, 672)], "Không", (352, 654))
    a.flow("a12", "e3", [E_("a12", "b"), (335, 780)])
    return a.finish()


BUILDERS = [bc30, bc31, bc32, bc33, bc34, bc35, bc36, bc37, bc38, bc39, bc40, bc41, bc42, bc43, bc44, bc45, bc46,
            bc47, bc48, bc49, bc50, bc51, bc52, bc55, bc56]

if __name__ == "__main__":
    built = [fn() for fn in BUILDERS]
    P.write(OUT / "bao-cao-ch2-native.xml")
    for d in built:
        print(d.e.get("name"), len(list(d.e.iter("Shape"))), "shapes", len(d.connectors), "connectors")
