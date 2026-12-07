"""Import the Chapter 4 diagrams into the VP project and export them for LaTeX.

  python vp_ch4.py                  # import into ../../K8s-Hub.vpp, then export
  python vp_ch4.py --no-import      # export only (e.g. after activating the VP licence)
  python vp_ch4.py --project X.vpp --figures DIR --native DIR --preview DIR

Steps, all with installed tools:
  1. Visual Paradigm ImportXML  : bao-cao-ch4-native.xml -> K8s-Hub.vpp (native UML diagrams).
  2. Visual Paradigm ExportDiagramImage -type svg : the diagrams as drawn by VP.
  3. Microsoft Edge (headless) prints each SVG to a one-page vector PDF with the
     system Arial font. VP's own PDF export (iText, WinAnsi) drops Vietnamese
     letters such as "ạ", "ề", "ữ", so it is not used.
Close the project in Visual Paradigm before running. While VP runs as an
evaluation copy, every export carries its watermark; after activating the
licence, run with --no-import to refresh the figures.
"""
from pathlib import Path
import argparse
import os
import re
import shutil
import subprocess
import sys
import tempfile

sys.stdout.reconfigure(encoding="utf-8")
HERE = Path(__file__).resolve().parent
BAOCAO = HERE.parent                       # uml/BaoCao
UML = BAOCAO.parent                        # uml
DOCS = UML.parent                          # K8s-Hub-docs
VP_SCRIPTS = Path(r"C:\Program Files\Visual Paradigm 18.1\scripts")
EDGE = next((p for p in (Path(r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"),
                         Path(r"C:\Program Files\Microsoft\Edge\Application\msedge.exe")) if p.exists()), None)
XML = BAOCAO / "bao-cao-ch4-native.xml"
FIGURES = {  # VP diagram name -> file name used by the LaTeX sources
    "BC 25 - Hạ tầng lab1": "25-infra-lab1",
    "BC 26 - Luồng tích hợp và triển khai": "26-cicd-overview",
    "BC 27 - Hoạt động pipeline Jenkins": "27-activity-pipeline",
    "BC 28 - Tuần tự triển khai": "28-sequence-deploy",
    "BC 29 - Luồng dữ liệu quan sát cho RCA": "29-telemetry-flow",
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
    a = ap.parse_args()
    project = Path(a.project).resolve()
    figures, native = Path(a.figures), Path(a.native)
    figures.mkdir(parents=True, exist_ok=True)
    native.mkdir(parents=True, exist_ok=True)
    if EDGE is None:
        sys.exit("Microsoft Edge not found: it is needed to print the SVG exports to PDF.")
    work = Path(tempfile.mkdtemp(prefix="vp-ch4-"))
    try:
        with open(BAOCAO / "vp_ch4.log", "w", encoding="utf-8") as log:
            if not a.no_import:
                print("ImportXML ->", project)
                vp("ImportXML", "-project", project, "-upgrade-project", "-file", XML, log=log)
            out = work / "svg"
            out.mkdir()
            print("ExportDiagramImage (svg)")
            # Names with Vietnamese letters do not survive cmd.exe: export all, then pick.
            vp("ExportDiagramImage", "-project", project, "-out", out, "-diagram", '"*"', "-type", "svg", log=log)
        found = {p.stem: p for p in out.rglob("*.svg")}
        print(f"    {len(found)} diagrams in the project")
        for name, stem in FIGURES.items():
            src = found.get(name)
            if src is None:
                print(f"!! not exported: {name}")
                continue
            shutil.copy2(src, native / src.name)
            shutil.copy2(src, figures / (stem + ".svg"))
            svg_to_pdf(src, figures / (stem + ".pdf"), work)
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
