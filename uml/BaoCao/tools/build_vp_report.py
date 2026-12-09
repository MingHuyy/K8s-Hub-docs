"""Build native, editable Visual Paradigm XML for the report diagrams BC 14, 16-19 and 23-24 (Chapter 2:
deployment and ERDs). The other Chapter 2 diagrams (BC 30-52) are built by build_vp_ch2.py.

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
from vpxml import Project, Diagram, prop, text_width  # noqa: E402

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


def pt(d, key, side, at=None):
    """A point on the edge of a shape: side t, b, l or r; at is the absolute x (t, b) or y (l, r),
    the middle of the edge by default. Connectors start and end on edges, never inside a box."""
    x, y, w, h = d.box(key)
    if side in ("t", "b"):
        return (x + w / 2 if at is None else at, y if side == "t" else y + h)
    return (x if side == "l" else x + w, y + h / 2 if at is None else at)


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
    L("Dependency", "b", "f", [pt(d, "b", "b", 385), pt(d, "f", "t", 385)], "HTTP", label=(391, 112))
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


BUILDERS = [bc14, bc16, bc17, bc18, bc19, bc23, bc24]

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
