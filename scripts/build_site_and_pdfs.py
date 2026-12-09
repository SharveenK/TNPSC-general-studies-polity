"""Build the HTML site (docs/) and PDFs (pdf/, docs/pdf/) from the Markdown notes.

Usage:  python scripts/build_site_and_pdfs.py
Needs:  pip install markdown pymupdf   and Microsoft Edge or Google Chrome (for HTML -> PDF).
Re-run after editing any note. Outputs are regenerated from scratch.
"""
import html
import re
import shutil
import subprocess
import sys
from pathlib import Path

import markdown

try:
    import pymupdf as fitz
except ImportError:  # older installs
    import fitz

ROOT = Path(__file__).resolve().parent.parent
DOCS = ROOT / "docs"
PDF_TOPIC = ROOT / "pdf" / "topic_wise_pdfs"
PDF_MASTER = ROOT / "pdf" / "master_revision"
TMP = ROOT / ".build_tmp"  # git-ignored

BROWSERS = [
    r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
    r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
]

NOTES = ROOT / "study_materials" / "topic_wise_notes"
# (group, slug, title, path, include_in_pdf)
ITEMS = []
for p in sorted(NOTES.glob("*.md")):
    ITEMS.append(("Topic notes", p.stem, p.read_text(encoding="utf-8").splitlines()[0].lstrip("# ").strip(), p, True))
EXTRA = [
    ("Current affairs", "22_current_affairs", ROOT / "study_materials/current_affairs/22_current_affairs.md", True),
    ("Guides", "article_guide", ROOT / "study_materials/article_guide/article_guide.md", True),
    ("Guides", "amendments_guide", ROOT / "study_materials/amendments/amendments_guide.md", True),
    ("Reference", "comparison_tables", ROOT / "data/references/comparison_tables.md", True),
    ("Reference", "landmark_cases", ROOT / "data/references/landmark_cases.md", True),
    ("Reference", "committees_commissions", ROOT / "data/references/committees_commissions.md", True),
    ("Revision", "last_minute_sheet", ROOT / "revision/quick_revision/last_minute_sheet.md", True),
    ("Revision", "timelines", ROOT / "revision/timelines/timelines.md", True),
    ("Revision", "mnemonics", ROOT / "revision/memory_techniques/mnemonics.md", True),
    ("Revision", "polity_master_mindmap", ROOT / "revision/mindmaps/polity_master_mindmap.md", False),
]
for g, slug, p, inc in EXTRA:
    ITEMS.append((g, slug, p.read_text(encoding="utf-8").splitlines()[0].lstrip("# ").strip(), p, inc))

CSS = """
:root{--ink:#1f2933;--muted:#5b6770;--accent:#1b5e8c;--line:#d5dbe0;--bg:#fff;--soft:#f3f6f9}
*{box-sizing:border-box}
body{font-family:'Segoe UI',Arial,sans-serif;color:var(--ink);background:var(--bg);line-height:1.55;margin:0;font-size:15px}
main{max-width:900px;margin:0 auto;padding:24px 20px 60px}
h1{font-size:1.7em;color:var(--accent);border-bottom:3px solid var(--accent);padding-bottom:6px;margin-top:0}
h2{font-size:1.25em;color:var(--accent);margin-top:1.6em;border-bottom:1px solid var(--line);padding-bottom:3px}
h3{font-size:1.05em;margin-top:1.2em}
table{border-collapse:collapse;width:100%;margin:12px 0;font-size:.93em}
th,td{border:1px solid var(--line);padding:6px 8px;text-align:left;vertical-align:top}
th{background:var(--soft)}
tr{break-inside:avoid}
blockquote{margin:10px 0;padding:6px 14px;border-left:4px solid var(--accent);background:var(--soft);color:var(--muted)}
code{background:var(--soft);padding:1px 4px;border-radius:3px;font-size:.92em}
pre{background:var(--soft);padding:10px;overflow-x:auto;border-radius:4px}
hr{border:0;border-top:1px solid var(--line);margin:24px 0}
nav.top{background:var(--accent);padding:10px 20px}
nav.top a{color:#fff;text-decoration:none;margin-right:16px;font-weight:600}
ul.index{list-style:none;padding:0}
ul.index li{padding:8px 10px;border-bottom:1px solid var(--line)}
ul.index a{color:var(--accent);text-decoration:none;font-weight:600}
.pdf{float:right;font-size:.85em}
h1,h2,h3{break-after:avoid}
@media print{nav.top{display:none}main{max-width:none;padding:0}body{font-size:12.5px}}
@media (max-width:600px){main{padding:14px 12px}table{display:block;overflow-x:auto}}
"""


def md_to_html(text: str) -> str:
    body = markdown.markdown(text, extensions=["tables", "fenced_code", "sane_lists"])
    body = re.sub(r'<pre><code class="language-mermaid">(.*?)</code></pre>',
                  lambda m: f'<pre class="mermaid">{m.group(1)}</pre>', body, flags=re.S)
    return body


def page(title: str, body: str, depth: str = "", mermaid: bool = False) -> str:
    script = ('<script type="module">import m from "https://cdn.jsdelivr.net/npm/mermaid@10/dist/mermaid.esm.min.mjs";'
              'm.initialize({startOnLoad:true});</script>') if mermaid else ""
    return (f'<!DOCTYPE html><html lang="en"><head><meta charset="utf-8">'
            f'<meta name="viewport" content="width=device-width,initial-scale=1">'
            f'<title>{html.escape(title)}</title><style>{CSS}</style></head><body>'
            f'<nav class="top"><a href="{depth}index.html">Home</a><a href="{depth}complete.html">Complete notes</a>'
            f'<a href="{depth}pdf/Indian_Polity_Master_Notes.pdf">Master PDF</a></nav>'
            f'<main>{body}</main>{script}</body></html>')


def find_browser() -> str:
    for b in BROWSERS:
        if Path(b).exists():
            return b
    sys.exit("Edge/Chrome not found; edit BROWSERS in the script.")


def html_to_pdf(browser: str, src: Path, dst: Path) -> None:
    dst.parent.mkdir(parents=True, exist_ok=True)
    if dst.exists():
        dst.unlink()
    subprocess.run([browser, "--headless=new", "--disable-gpu", "--no-pdf-header-footer",
                    f"--user-data-dir={TMP / 'profile'}", f"--print-to-pdf={dst}", src.as_uri()],
                   check=True, timeout=120, capture_output=True)
    if not dst.exists() or dst.stat().st_size < 1000:
        sys.exit(f"PDF not produced: {dst}")


def number_pages(pdf: Path, label: str) -> int:
    doc = fitz.open(pdf)
    n = len(doc)
    for i, pg in enumerate(doc, 1):
        r = pg.rect
        pg.insert_text((r.width / 2 - 60, r.height - 22), f"{label}  |  Page {i} of {n}",
                       fontsize=8, fontname="helv", color=(0.35, 0.4, 0.45))
    tmp = pdf.with_suffix(".tmp.pdf")
    doc.save(tmp)
    doc.close()
    tmp.replace(pdf)
    return n


def main() -> None:
    for d in (DOCS, PDF_TOPIC, PDF_MASTER, TMP):
        if d.exists() and d != DOCS:
            shutil.rmtree(d)
    for sub in ("topics", "pdf"):
        if (DOCS / sub).exists():
            shutil.rmtree(DOCS / sub)
    for f in list(DOCS.glob("*.html")):
        f.unlink()
    for d in (DOCS / "topics", DOCS / "pdf", PDF_TOPIC, PDF_MASTER, TMP):
        d.mkdir(parents=True, exist_ok=True)

    browser = find_browser()
    bodies = {}
    for g, slug, title, path, inc in ITEMS:
        body = md_to_html(path.read_text(encoding="utf-8"))
        bodies[slug] = body
        has_pdf = inc
        extra = f'<a class="pdf" href="../pdf/{slug}.pdf">Download PDF</a>' if has_pdf else ""
        (DOCS / "topics" / f"{slug}.html").write_text(
            page(title, extra + body, "../", mermaid="mermaid" in body), encoding="utf-8")

    # PDFs per item (+ page numbers) and master
    pdfs = []
    for g, slug, title, path, inc in ITEMS:
        if not inc:
            continue
        src = TMP / f"{slug}.html"
        src.write_text(page(title, bodies[slug]), encoding="utf-8")
        out = PDF_TOPIC / f"{slug}.pdf"
        html_to_pdf(browser, src, out)
        number_pages(out, title[:60])
        shutil.copy(out, DOCS / "pdf" / f"{slug}.pdf")
        pdfs.append((g, title, out))
        print("pdf", out.name)

    # cover
    cover = ('<h1 style="margin-top:35vh;font-size:2.2em">TNPSC Indian Polity<br>Complete Master Notes</h1>'
             '<p>Combined Technical Services Examination (Code 503) – Part B, Unit IV</p>'
             '<p>English + Tanglish notes, guides, reference tables, revision sheets.</p>'
             '<p style="color:#b00020"><b>Verify exam-critical numbers against official sources before relying on them.</b></p>')
    cov = TMP / "cover.html"
    cov.write_text(page("Cover", cover), encoding="utf-8")
    cover_pdf = TMP / "cover.pdf"
    html_to_pdf(browser, cov, cover_pdf)

    master = fitz.open(cover_pdf)
    toc = []
    for g, title, p in pdfs:
        start = len(master) + 1
        part = fitz.open(p)
        master.insert_pdf(part)
        part.close()
        toc.append([1, title, start])
    master.set_toc(toc)
    mpath = PDF_MASTER / "Indian_Polity_Master_Notes.pdf"
    master.save(mpath)
    master.close()
    # master gets its own continuous page numbers (second line, below the per-section footer)
    doc = fitz.open(mpath)
    n = len(doc)
    for i, pg in enumerate(doc, 1):
        if i == 1:
            continue
        r = pg.rect
        pg.insert_text((r.width - 90, r.height - 22), f"Master {i}/{n}", fontsize=8, fontname="helv",
                       color=(0.35, 0.4, 0.45))
    tmp = mpath.with_suffix(".tmp.pdf")
    doc.set_toc(toc)
    doc.save(tmp)
    doc.close()
    tmp.replace(mpath)
    shutil.copy(mpath, DOCS / "pdf" / mpath.name)
    print("master pages:", n)

    # complete.html (all notes in one page)
    parts = [f'<section id="{slug}">{bodies[slug]}</section><hr>' for g, slug, t, p, inc in ITEMS if inc]
    (DOCS / "complete.html").write_text(
        page("Complete notes", "<h1>Complete Notes</h1>" + "".join(parts)), encoding="utf-8")

    # index
    groups = {}
    for g, slug, title, path, inc in ITEMS:
        groups.setdefault(g, []).append((slug, title, inc))
    idx = ["<h1>TNPSC Indian Polity – Study Notes</h1>",
           "<p>Combined Technical Services Examination (Code 503) · Part B · Unit IV. "
           "English + Tanglish. <a href='pdf/Indian_Polity_Master_Notes.pdf'><b>Download the master PDF</b></a> · "
           "<a href='complete.html'>Read everything on one page</a></p>"]
    for g, items in groups.items():
        idx.append(f"<h2>{g}</h2><ul class='index'>")
        for slug, title, inc in items:
            pdf = f" &nbsp;<small><a href='pdf/{slug}.pdf'>PDF</a></small>" if inc else ""
            idx.append(f"<li><a href='topics/{slug}.html'>{html.escape(title)}</a>{pdf}</li>")
        idx.append("</ul>")
    (DOCS / "index.html").write_text(page("TNPSC Indian Polity", "".join(idx)), encoding="utf-8")
    (DOCS / ".nojekyll").write_text("", encoding="utf-8")

    shutil.rmtree(TMP, ignore_errors=True)
    print("done:", len(ITEMS), "pages")


if __name__ == "__main__":
    main()
