"""Import report diagrams into the VP project and export them for LaTeX (BC 14, 16-19, 23-52).

  python vp_ch4.py --rebuild        # back up ../../K8s-Hub.vpp, build it again from the four XML sources, export all
  python vp_ch4.py                  # import bao-cao-ch4-native.xml into ../../K8s-Hub.vpp, export all
  python vp_ch4.py --no-import      # export only
  python vp_ch4.py --xml A.xml --xml B.xml --only 09 13 22   # import these files, write three figures
  python vp_ch4.py --project X.vpp --figures DIR --native DIR --preview DIR

Importing a file again updates the elements with the same ids but keeps shapes and
connectors that the new file no longer has, so after removing or re-keying anything
use --rebuild (the sources are reference-project.xml, bao-cao-native.xml from
build_vp_report.py, bao-cao-ch2-native.xml from build_vp_ch2.py and bao-cao-ch4-native.xml
from build_vp_ch4.py).

Steps, all with installed tools:
  1. Visual Paradigm ImportXML  : the XML files -> K8s-Hub.vpp (native UML diagrams).
  2. Visual Paradigm ExportDiagramImage -type svg : the diagrams as drawn by VP.
  3. Microsoft Edge (headless) prints each SVG to a one-page vector PDF with the
     system Arial font. VP's own PDF export (iText, WinAnsi) drops Vietnamese
     letters such as "ạ", "ề", "ữ", so it is not used.
Close the project in Visual Paradigm before running. An evaluation copy stamps
its watermark on every export; with a licensed or Community Edition install,
run with --no-import to refresh the figures.
"""
from pathlib import Path
import argparse
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time

sys.stdout.reconfigure(encoding="utf-8")
HERE = Path(__file__).resolve().parent
BAOCAO = HERE.parent                       # uml/BaoCao
UML = BAOCAO.parent                        # uml
DOCS = UML.parent                          # K8s-Hub-docs
# Licensed edition on the first machine, Community Edition (CE) on the second; VP_HOME overrides both.
VP_SCRIPTS = next((p / "scripts" for p in (Path(os.environ.get("VP_HOME", "-")),
                                            Path(r"C:\Program Files\Visual Paradigm 18.1"),
                                            Path(r"C:\Program Files\Visual Paradigm CE 18.1"))
                   if (p / "scripts").is_dir()), Path(r"C:\Program Files\Visual Paradigm 18.1\scripts"))
EDGE = next((p for p in (Path(r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"),
                         Path(r"C:\Program Files\Microsoft\Edge\Application\msedge.exe")) if p.exists()), None)
XML = BAOCAO / "bao-cao-ch4-native.xml"
# Every source of K8s-Hub.vpp, in import order: the reference model (physical tables used by the ERDs),
# BC 14, 16-19, 23-24 (build_vp_report.py), BC 30-52 (build_vp_ch2.py) and BC 25-29 (build_vp_ch4.py).
REBUILD_FROM = (HERE / "reference-project.xml", BAOCAO / "bao-cao-native.xml", BAOCAO / "bao-cao-ch2-native.xml", XML)
FIGURES = {  # VP diagram name -> file name used by the LaTeX sources (BC 16 is kept but not used)
    "BC 14 - Triển khai": "14-deployment",
    "BC 16 - ERD nghiệp vụ lõi": "16-erd-core",
    "BC 17 - ERD công cụ MCP": "17-erd-tools",
    "BC 18 - ERD kỹ năng": "18-erd-skills",
    "BC 19 - ERD cấu hình trọng số": "19-erd-settings",
    "BC 23 - ERD tài khoản hội thoại": "23-erd-chat",
    "BC 24 - ERD phê duyệt RCA": "24-erd-rca",
    "BC 25 - Hạ tầng lab1": "25-infra-lab1",
    "BC 26 - Luồng tích hợp và triển khai": "26-cicd-overview",
    "BC 27 - Hoạt động pipeline Jenkins": "27-activity-pipeline",
    "BC 28 - Tuần tự triển khai": "28-sequence-deploy",
    "BC 29 - Luồng dữ liệu quan sát cho RCA": "29-telemetry-flow",
    "BC 30 - Use case tổng quan": "30-uc-tong-quan",
    "BC 31 - UC Tra cứu cụm qua hội thoại": "31-uc-hoi-thoai",
    "BC 32 - UC Đề xuất thay đổi tài nguyên": "32-uc-de-xuat",
    "BC 33 - UC Phê duyệt và thực thi thay đổi": "33-uc-phe-duyet",
    "BC 34 - UC Chẩn đoán nguyên nhân gốc": "34-uc-chan-doan",
    "BC 35 - UC Quản lý kỹ năng và công cụ": "35-uc-ky-nang",
    "BC 36 - UC Quản trị người dùng và cấu hình": "36-uc-quan-tri",
    "BC 37 - HĐ Tra cứu cụm qua hội thoại": "37-hd-hoi-thoai",
    "BC 38 - HĐ Đề xuất và phê duyệt thay đổi": "38-hd-phe-duyet",
    "BC 39 - HĐ Chẩn đoán nguyên nhân gốc": "39-hd-chan-doan",
    "BC 40 - HĐ Chạy kịch bản kỹ năng": "40-hd-ky-nang",
    "BC 41 - Sơ đồ lớp pha phân tích": "41-lop-phan-tich",
    "BC 42 - TT Tra cứu cụm qua hội thoại": "42-tt-hoi-thoai",
    "BC 43 - TT Đề xuất thay đổi tài nguyên": "43-tt-de-xuat",
    "BC 44 - TT Phê duyệt và thực thi thay đổi": "44-tt-phe-duyet",
    "BC 45 - TT Chẩn đoán nguyên nhân gốc": "45-tt-chan-doan",
    "BC 46 - TTh Phiếu đề xuất thay đổi": "46-st-phieu",
    "BC 47 - TTh Lượt chẩn đoán": "47-st-chan-doan",
    "BC 48 - TTh Báo cáo chẩn đoán": "48-st-bao-cao",
    "BC 49 - Package tổng quan": "49-pk-tong-quan",
    "BC 50 - Package modules": "50-pk-modules",
    "BC 51 - Package api và services": "51-pk-api-services",
    "BC 52 - Package frontend": "52-pk-frontend",
}
NOISE = ("\tat ", "Caused by", "java.io.IOException: Cannot run program \"wmic\"", "OpenJDK", "WARNING:",
         "start startup", "getLicenseKey", "finish startup", "\t...", "[Key-Mapping]")


def vp(tool, *args, log):
    env = dict(os.environ, HEADLESS="true")
    # cmd.exe here does not search the current folder, so the .bat is called as .\name.bat;
    # one raw command line lets "*" reach Java with its quotes (no wildcard expansion).
    parts = [a if a.startswith("-") or a == '"*"' else f'"{a}"' for a in map(str, args)]
    cmd = f"cmd /c .\\{tool}.bat " + " ".join(parts)
    r = subprocess.run(cmd, cwd=VP_SCRIPTS, env=env, capture_output=True, text=True, encoding="utf-8", errors="replace")
    out = r.stdout + r.stderr
    log.write(f"$ {cmd}\n{out}\n")
    for line in out.splitlines():
        if line.strip() and not line.startswith(NOISE):
            print("   ", line)
    return r.returncode


FOOTER_PAD = 18  # px added below the diagram for the Community Edition footer


def move_footer_below(text):
    """VP CE draws "Powered By Visual Paradigm Community Edition" (text + logo, one <g>) inside the
    last 13 px of the canvas, where it can cross shapes. Keep the footer as it is, but grow the canvas
    and move that group into the new empty strip. Returns the SVG unchanged if there is no footer."""
    i = text.find("Powered By")
    g = text.rfind("<g ", 0, i)
    if i < 0 or g < 0:
        return text
    text = text[:g] + f'<g transform="translate(0,{FOOTER_PAD})" ' + text[g + 3:]
    root = re.search(r"<svg\b[^>]*>", text).group(0)
    h = float(re.search(r'\sheight="([\d.]+)"', root).group(1))
    new = re.sub(r'(\sheight=")[\d.]+(")', lambda m: f"{m.group(1)}{h + FOOTER_PAD:g}{m.group(2)}", root, count=1)
    new = re.sub(r'(viewbox="[\d.]+ [\d.]+ [\d.]+ )([\d.]+)"', lambda m: f'{m.group(1)}{float(m.group(2)) + FOOTER_PAD:g}"',
                 new, count=1, flags=re.I)
    return text.replace(root, new, 1)


def svg_to_pdf(svg, pdf, work):
    """Print one SVG to a PDF page of exactly the SVG's size."""
    tag = re.search(r"<svg\b[^>]*>", svg.read_text(encoding="utf-8")).group(0)
    w = re.search(r'\swidth="([\d.]+)', tag).group(1)
    h = re.search(r'\sheight="([\d.]+)', tag).group(1)
    local = work / (pdf.stem + ".svg")
    shutil.copy2(svg, local)
    html = work / (pdf.stem + ".html")
    html.write_text(
        '<!DOCTYPE html><html><head><meta charset="utf-8"><style>'
        f"@page{{size:{w}px {h}px;margin:0}}html,body{{margin:0;padding:0}}"
        f"img{{display:block;width:{w}px;height:{h}px}}</style></head>"
        f'<body><img src="{local.name}"></body></html>', encoding="utf-8")
    subprocess.run([str(EDGE), "--headless=new", "--disable-gpu", "--no-first-run",
                    f"--user-data-dir={work / 'edge-profile'}", "--no-pdf-header-footer",
                    f"--print-to-pdf={pdf}", html.as_uri()], check=True, capture_output=True, timeout=180)
    try:  # optional check: exactly one page
        import pymupdf
        with pymupdf.open(pdf) as doc:
            if len(doc) != 1:
                print(f"!! {pdf.name}: {len(doc)} pages")
    except ImportError:
        pass


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--project", default=str(UML / "K8s-Hub.vpp"))
    ap.add_argument("--figures", default=str(DOCS / "latex" / "figures"), help="PDF + SVG used by LaTeX")
    ap.add_argument("--native", default=str(BAOCAO / "NativeExports"), help="raw VP exports")
    ap.add_argument("--preview", default="", help="optional folder for PNG previews (needs PyMuPDF)")
    ap.add_argument("--no-import", action="store_true")
    ap.add_argument("--xml", action="append", default=[],
                    help="XML file(s) to import (default: bao-cao-ch4-native.xml); repeatable")
    ap.add_argument("--only", nargs="*", default=[],
                    help="figure numbers or file stems to write (default: every diagram in FIGURES)")
    ap.add_argument("--rebuild", action="store_true",
                    help="move the project to uml/_backup/ and build it again from REBUILD_FROM; needed whenever "
                         "a diagram loses or moves shapes, because importing into an existing project merges them")
    a = ap.parse_args()
    project = Path(a.project).resolve()
    if a.rebuild:
        if a.xml or a.no_import:
            sys.exit("--rebuild imports REBUILD_FROM; do not combine it with --xml or --no-import")
        if project.exists():
            backup = UML / "_backup" / f"{project.stem}.{time.strftime('%Y%m%d-%H%M%S')}-truoc-dung-lai.vpp"
            backup.parent.mkdir(exist_ok=True)
            shutil.move(project, backup)
            print("Backup", project.name, "->", backup)
        a.xml = [str(p) for p in REBUILD_FROM]  # ImportXML creates the project; its name is the file name
    figures, native = Path(a.figures), Path(a.native)
    figures.mkdir(parents=True, exist_ok=True)
    native.mkdir(parents=True, exist_ok=True)
    if EDGE is None:
        sys.exit("Microsoft Edge not found: it is needed to print the SVG exports to PDF.")
    work = Path(tempfile.mkdtemp(prefix="vp-ch4-"))
    try:
        with open(BAOCAO / "vp_ch4.log", "w", encoding="utf-8") as log:
            if not a.no_import:
                for xml in (a.xml or [XML]):
                    print("ImportXML", Path(xml).name, "->", project)
                    vp("ImportXML", "-project", project, "-upgrade-project", "-file", Path(xml).resolve(), log=log)
            out = work / "svg"
            out.mkdir()
            print("ExportDiagramImage (svg)")
            # Names with Vietnamese letters do not survive cmd.exe: export all, then pick.
            vp("ExportDiagramImage", "-project", project, "-out", out, "-diagram", '"*"', "-type", "svg", log=log)
        found = {p.stem: p for p in out.rglob("*.svg")}
        print(f"    {len(found)} diagrams in the project")
        for name, stem in FIGURES.items():
            if a.only and not any(stem == o or stem.startswith(o.zfill(2) + "-") for o in a.only):
                continue
            src = found.get(name)
            if src is None:
                print(f"!! not exported: {name}")
                continue
            shutil.copy2(src, native / src.name)  # raw VP export
            fig_svg = figures / (stem + ".svg")
            fig_svg.write_text(move_footer_below(src.read_text(encoding="utf-8")), encoding="utf-8")
            svg_to_pdf(fig_svg, figures / (stem + ".pdf"), work)
            print(f"-> {figures / (stem + '.pdf')}")
            if a.preview:
                import pymupdf
                Path(a.preview).mkdir(parents=True, exist_ok=True)
                with pymupdf.open(figures / (stem + ".pdf")) as doc:
                    doc[0].get_pixmap(dpi=110).save(Path(a.preview) / (stem + ".png"))
    finally:
        shutil.rmtree(work, ignore_errors=True)


if __name__ == "__main__":
    main()
