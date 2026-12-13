"""Build native, editable Visual Paradigm XML for the report diagrams BC 14 (deployment), BC 53 (ORM) and
BC 54 (ERD) of Chapter 2. The other Chapter 2 diagrams (BC 30-52) are built by build_vp_ch2.py.

Every shape, connector and label position is authored here; nothing is converted from
PlantUML (the old sources in ../PlantUML are kept read-only for reference). The ORM and the ERD
show the physical tables of tools/reference-project.xml, the model the project was started
from: they are drawn, not copied, so the tables keep every column and constraint. The phrases
at the two ends of each foreign key (the roles of roles()) are stored in that file.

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


def table_size(name):
    cols = TABLES[name]["cols"]
    wname = max(text_width(n, bold=pk, pad=0) for n, _, pk in cols)
    wtype = max(text_width(t, bold=pk, pad=0) for _, t, pk in cols)
    w = max(24 + wname + 22 + wtype + 30, text_width(name, bold=True) + 20)
    return round(w), HEAD + ROW * len(cols) + 6


def table(d, name, x, y, w=None, fill=None):
    w0, h = table_size(name)
    w = w or w0
    d.shape("DBTable", name, name, x, y, w, h, model_id=TABLES[name]["id"], fill=fill,
            props={"showColumnsMode": (1, "IntegerProperty")})
    dp = d.e.find("DiagramProperties")
    if dp.find("BooleanProperty[@name='_showColumnUserType']") is None:
        # Draw the PostgreSQL type of each column (jsonb, timestamptz, UUID) instead of the generic one.
        prop(dp, "_showColumnUserType", True, "BooleanProperty")
    return x, y, w, h


# ---------------------------------------------------------------------------
# Small helpers shared by the diagrams
# ---------------------------------------------------------------------------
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
    # K8s-Hub's own classifier service (self-hosted Prompt Guard 2, on a machine of the team reached over
    # Tailscale since GitOps d6b2f58, 13/12/2026); not one of the third-party services on the right.
    S("Node", "n-pg", "Máy chạy Prompt Guard", 20, 140, 180, 85, align=0)
    S("Artifact", "pg", "Prompt Guard 2 86M", 32, 172, 156, 40, parent="n-pg")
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
    L("Dependency", "a", "db", [pt(d, "a", "l", 340), pt(d, "db", "r", 340)], "SQL", label=(158, 344))
    L("Dependency", "a", "n-pg", [pt(d, "a", "l", 315), (175, 315), pt(d, "n-pg", "b", 175)], "HTTP qua\nTailscale",
      label=(108, 248))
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
# BC 53 - ORM, BC 54 - ERD: the whole database in one diagram each, drawn as the reference thesis
# draws them (ORM classes «ORM Persistable» in blue, ERD tables in orange, role names at both ends)
# ===========================================================================
CLASS = {"users": "User", "refresh_tokens": "RefreshToken", "chat_threads": "ChatThread", "messages": "Message",
         "tool_calls": "ToolCall", "approvals": "Approval", "rca_runs": "RcaRun", "rca_hypotheses": "RcaHypothesis",
         "rca_weights": "RcaWeight", "settings_overrides": "SettingOverride", "settings_changes": "SettingChange",
         "skills": "SkillRecord", "skill_files": "SkillFile", "skill_runs": "SkillRun", "tool_settings": "ToolSetting",
         "custom_tools": "CustomTool", "mcp_servers": "McpServer", "mcp_tools": "McpTool", "tool_runs": "ToolRun"}
ORM_TYPE = {"UUID": "UUID", "text": "Text", "jsonb": "JSON", "int4": "Integer", "float8": "Float", "bool": "Boolean",
            "timestamptz": "DateTime", "bytea": "Bytes"}
# ON DELETE CASCADE: the child lives and dies with its parent, drawn as a composition.
COMPOSED = {("refresh_tokens", "user_id"), ("chat_threads", "user_id"), ("messages", "thread_id"),
            ("tool_calls", "message_id"), ("rca_hypotheses", "run_id"), ("skill_files", "skill_name"),
            ("mcp_tools", "server_id")}
# Child-end roles named by a SQLAlchemy relationship (the others take the child table's name).
CHILD_ROLE = {("refresh_tokens", "user_id"): "refresh_tokens", ("chat_threads", "user_id"): "threads",
              ("chat_threads", "rca_run_id"): "threads", ("messages", "thread_id"): "messages",
              ("tool_calls", "message_id"): "tool_calls", ("rca_hypotheses", "run_id"): "hypotheses",
              ("approvals", "reverts_id"): "reverted_by"}
ERD_FILL = "Cr:245,182,122,255"  # the orange of the reference thesis' ERD


def roles(child, col):
    """(parent role, child role): the foreign key names the parent (user_id -> user), the child end the rows."""
    parent = {"skill_name": "skill", "reverts_id": "reverts"}.get(col, col[:-3] if col.endswith("_id") else col)
    return parent, CHILD_ROLE.get((child, col), child)


def orm_class(d, t, x, y, w=None):
    """An «ORM Persistable» class: the columns of table t but its foreign keys (drawn as associations)."""
    fk = {c for (tt, c) in FKS if tt == t}
    attrs = [("trigger" if n == "trig" else n, "String" if ty.startswith("varchar") else ORM_TYPE[ty], pk)
             for n, ty, pk in TABLES[t]["cols"] if n not in fk]
    texts = ["<<ORM Persistable>>"] + [("<<PK>> " if pk else "") + f"-{n} : {ty}" for n, ty, pk in attrs]
    w = w or round(max(max(text_width(s) for s in texts), text_width(CLASS[t], bold=True)) + 12)
    h = 44 + 14 * len(attrs)
    d.shape("Class", t, CLASS[t], x, y, w, h, props={"visibilityStyle": (1, "IntegerProperty"),
                                                       "requestResetCaptionSize": (True, "BooleanProperty")})
    d.stereotype(t, "ORM Persistable", "Class")
    m = d.items[t]["model"]
    for i, (n, ty, pk) in enumerate(attrs):
        ap = d.model("Attribute", n, f"{t}/attr{i}", m).find("ModelProperties")
        E.SubElement(prop(ap, "type", typ="TextModelProperty"), "StringValue", {"value": ty})
        prop(ap, "visibility", "private")
        if pk:
            E.SubElement(prop(ap, "stereotypes", typ="ModelRefsProperty"), "ModelRef",
                         {"id": P.stereotype("PK", "Attribute")})
    return x, y, w, h


def orm_link(d, child, col, pts):
    """pts run from the parent (the referenced class) to the child."""
    parent = FKS[(child, col)][1]
    if (child, col) in COMPOSED:
        d.link("Association", parent, child, pts, ends=(("1", "Composited"), ("0..*", "None")), roles=roles(child, col))
    else:
        d.link("Association", parent, child, pts, ends=(("0..1", "None"), ("0..*", "None")), roles=roles(child, col),
               nav=("true", "false"))


def bc53():
    d = Diagram(P, "53-orm", "BC 53 - Sơ đồ ORM", "ClassDiagram")
    d.link_pad = 14  # keeps the arrowheads, crosses and diamonds whole
    pos = {"settings_changes": (10, 10), "settings_overrides": (190, 10), "tool_settings": (370, 10),
           "custom_tools": (560, 10), "tool_runs": (780, 10), "mcp_servers": (980, 10), "mcp_tools": (1270, 10),
           "skills": (1520, 200), "skill_files": (1520, 420), "skill_runs": (1520, 560), "refresh_tokens": (150, 380),
           "rca_hypotheses": (10, 560), "rca_weights": (10, 800), "rca_runs": (320, 520), "chat_threads": (640, 520),
           "messages": (643, 720), "tool_calls": (965, 760), "approvals": (1260, 560)}
    orm_class(d, "users", 520, 250, w=420)
    for t, (x, y) in pos.items():
        orm_class(d, t, x, y)
    E_ = lambda k, s, at=None: pt(d, k, s, at)  # noqa: E731
    L = lambda c, col, pts: orm_link(d, c, col, pts)  # noqa: E731
    L("tool_settings", "updated_by", [E_("users", "l", 280), (430, 280), E_("tool_settings", "b", 430)])
    L("settings_overrides", "updated_by", [E_("users", "l", 320), (300, 320), E_("settings_overrides", "b", 300)])
    L("settings_changes", "actor_id", [E_("users", "l", 360), (130, 360), E_("settings_changes", "b", 130)])
    L("refresh_tokens", "user_id", [E_("users", "l", 400), E_("refresh_tokens", "r", 400)])
    L("custom_tools", "created_by", [E_("users", "t", 640), E_("custom_tools", "b", 640)])
    L("tool_runs", "actor_id", [E_("users", "t", 850), E_("tool_runs", "b", 850)])
    L("mcp_servers", "created_by", [E_("users", "r", 268), (1060, 268), E_("mcp_servers", "b", 1060)])
    L("mcp_tools", "policy_updated_by", [E_("users", "r", 306), (1300, 306), E_("mcp_tools", "b", 1300)])
    L("skills", "created_by", [E_("users", "r", 344), (1380, 344), (1380, 230), E_("skills", "l", 230)])
    L("skills", "updated_by", [E_("users", "r", 382), (1420, 382), (1420, 270), E_("skills", "l", 270)])
    L("mcp_tools", "server_id", [E_("mcp_servers", "r", 90), E_("mcp_tools", "l", 90)])
    L("skill_files", "skill_name", [E_("skills", "b", 1597), E_("skill_files", "t", 1597)])
    L("rca_runs", "requested_by", [E_("users", "b", 560), (560, 470), (410, 470), E_("rca_runs", "t", 410)])
    L("chat_threads", "user_id", [E_("users", "b", 700), E_("chat_threads", "t", 700)])
    L("approvals", "requested_by", [E_("users", "b", 800), (800, 480), (1290, 480), E_("approvals", "t", 1290)])
    L("approvals", "decided_by", [E_("users", "b", 920), (920, 460), (1400, 460), E_("approvals", "t", 1400)])
    L("chat_threads", "rca_run_id", [E_("rca_runs", "r", 580), E_("chat_threads", "l", 580)])
    L("rca_hypotheses", "run_id", [E_("rca_runs", "l", 650), E_("rca_hypotheses", "r", 650)])
    L("approvals", "thread_id", [E_("chat_threads", "r", 600), E_("approvals", "l", 600)])
    L("messages", "thread_id", [E_("chat_threads", "b", 732), E_("messages", "t", 732)])
    L("tool_calls", "message_id", [E_("messages", "r", 860), E_("tool_calls", "l", 860)])
    L("tool_calls", "approval_id", [E_("approvals", "l", 860), E_("tool_calls", "r", 860)])
    ax, ay, aw, ah = d.box("approvals")
    L("rca_runs", "approval_id", [E_("approvals", "b", 1300), (1300, ay + ah + 66), (410, ay + ah + 66),
                                  E_("rca_runs", "b", 410)])
    L("approvals", "reverts_id", [(ax + aw, 790), (ax + aw + 95, 790), (ax + aw + 95, 880), (ax + aw, 880)])
    return d


def bc54():
    """The same layout as BC 53, with the bigger tables. The phrases at the two ends of each foreign key
    (its parent and child roles, see roles()) are stored in reference-project.xml."""
    d = Diagram(P, "54-erd", "BC 54 - Sơ đồ ERD", "ERDiagram")
    d.link_pad = 12
    pos = {"settings_changes": (10, 10), "settings_overrides": (250, 10), "tool_settings": (490, 10),
           "custom_tools": (730, 10), "tool_runs": (1010, 10), "mcp_servers": (1260, 10), "mcp_tools": (1620, 10),
           "skills": (1920, 250), "skill_files": (1920, 460), "skill_runs": (1920, 900), "refresh_tokens": (220, 470),
           "rca_hypotheses": (10, 680), "rca_weights": (10, 980), "rca_runs": (420, 620), "chat_threads": (830, 620),
           "messages": (826, 880), "tool_calls": (1230, 940), "approvals": (1600, 660)}
    table(d, "users", 700, 330, w=420, fill=ERD_FILL)
    for t, (x, y) in pos.items():
        table(d, t, x, y, fill=ERD_FILL)
    E_ = lambda k, s, at=None: pt(d, k, s, at)  # noqa: E731

    def L(child, col, pts):
        mid, parent = FKS[(child, col)]
        d.link("DBForeignKey", parent, child, pts, model_id=mid, phrases=roles(child, col))

    L("tool_settings", "updated_by", [E_("users", "l", 360), (600, 360), E_("tool_settings", "b", 600)])
    L("settings_overrides", "updated_by", [E_("users", "l", 400), (420, 400), E_("settings_overrides", "b", 420)])
    L("settings_changes", "actor_id", [E_("users", "l", 440), (180, 440), E_("settings_changes", "b", 180)])
    L("refresh_tokens", "user_id", [E_("users", "l", 490), E_("refresh_tokens", "r", 490)])
    L("custom_tools", "created_by", [E_("users", "t", 850), E_("custom_tools", "b", 850)])
    L("tool_runs", "actor_id", [E_("users", "t", 1060), E_("tool_runs", "b", 1060)])
    L("mcp_servers", "created_by", [E_("users", "r", 360), (1300, 360), E_("mcp_servers", "b", 1300)])
    L("mcp_tools", "policy_updated_by", [E_("users", "r", 400), (1660, 400), E_("mcp_tools", "b", 1660)])
    L("skills", "created_by", [E_("users", "r", 440), (1760, 440), (1760, 290), E_("skills", "l", 290)])
    L("skills", "updated_by", [E_("users", "r", 480), (1800, 480), (1800, 330), E_("skills", "l", 330)])
    L("mcp_tools", "server_id", [E_("mcp_servers", "r", 110), E_("mcp_tools", "l", 110)])
    L("skill_files", "skill_name", [E_("skills", "b", 2020), E_("skill_files", "t", 2020)])
    L("rca_runs", "requested_by", [E_("users", "b", 740), (740, 575), (540, 575), E_("rca_runs", "t", 540)])
    L("chat_threads", "user_id", [E_("users", "b", 900), E_("chat_threads", "t", 900)])
    L("approvals", "requested_by", [E_("users", "b", 1000), (1000, 590), (1660, 590), E_("approvals", "t", 1660)])
    L("approvals", "decided_by", [E_("users", "b", 1100), (1100, 565), (1760, 565), E_("approvals", "t", 1760)])
    L("chat_threads", "rca_run_id", [E_("rca_runs", "r", 660), E_("chat_threads", "l", 660)])
    L("rca_hypotheses", "run_id", [E_("rca_runs", "l", 760), E_("rca_hypotheses", "r", 760)])
    L("approvals", "thread_id", [E_("chat_threads", "r", 700), E_("approvals", "l", 700)])
    L("messages", "thread_id", [E_("chat_threads", "b", 940), E_("messages", "t", 940)])
    L("tool_calls", "message_id", [E_("messages", "r", 1050), E_("tool_calls", "l", 1050)])
    L("tool_calls", "approval_id", [E_("approvals", "l", 1050), E_("tool_calls", "r", 1050)])
    ax, ay, aw, ah = d.box("approvals")
    L("rca_runs", "approval_id", [E_("approvals", "b", 1640), (1640, ay + ah + 48), (540, ay + ah + 48),
                                  E_("rca_runs", "b", 540)])
    L("approvals", "reverts_id", [(ax + aw, 760), (ax + aw + 95, 760), (ax + aw + 95, 860), (ax + aw, 860)])
    return d


BUILDERS = [bc14, bc53, bc54]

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
