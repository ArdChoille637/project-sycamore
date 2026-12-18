"""Build the Project Samara presentation book: one PDF for a clear-sleeve display book, printed double-sided.

    python book/build_book.py [--out DIR] [--version TEXT]

Layout: front cover, the fixed pages in pages.html (one <section class="pg"> per page), the printed test kit
(04_cad/workbench/WORKBENCH_KIT.md, without its own contents table) flowing in at <!--KIT-->, a closing page,
and the back cover. Page 1 is the front cover, so footer numbers are real book page numbers; odd pages are
right-hand pages. Margins are even (sleeves need no binding gutter).

Charts in figs/ were drawn from the simulation logs in /mnt/project-files (see SOURCES.md); the other images
are the figures the simulation modules write into their output/ folders, the CAD renders, and Unity stills.

Needs the Python `markdown` and `pypdfium2` packages and Node.js with Playwright (Chromium).
"""
import argparse
import datetime
import pathlib
import subprocess
import markdown
import pypdfium2 as pdfium

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent
KIT = ROOT / "04_cad" / "workbench"
NAME = "Project_Samara_presentation_book"
FIXED_BEFORE_KIT = 36      # pages 1..36 come before the kit

PRINT_JS = r"""
const { chromium } = require('playwright');
(async () => {
  const [html, pdf, plain] = process.argv.slice(2);
  const b = await chromium.launch();
  const p = await b.newPage();
  await p.goto('file://' + html, { waitUntil: 'networkidle' });
  if (plain === '1') { await p.pdf({ path: pdf, preferCSSPageSize: true, printBackground: true }); await b.close(); return; }
  await p.pdf({ path: pdf, preferCSSPageSize: true, printBackground: true,
    displayHeaderFooter: true, headerTemplate: '<span></span>',
    footerTemplate: '<div style="font-family:Inter,Arial,sans-serif;font-size:7.5px;color:#666;width:100%;text-align:center">Project Samara · <span class="pageNumber"></span></div>' });
  await b.close();
})();
"""


def version_line():
    try:
        sha = subprocess.run(["git", "-C", str(ROOT), "rev-parse", "--short", "HEAD"], capture_output=True, text=True).stdout.strip()
    except OSError:
        sha = ""
    v = f"1.0 · {datetime.date.today().isoformat()}"
    return v + (f" · built from {sha}" if sha else "")


def kit_html():
    md = (KIT / "WORKBENCH_KIT.md").read_text()
    a, b = md.index("## Contents"), md.index("## 1. ")
    md = md[:a] + md[b:]
    md = md.replace("# Project Samara: printed test kit", "# Printed test kit: workbench reference", 1)
    body = markdown.markdown(md, extensions=["tables", "fenced_code", "md_in_html"])
    # kit image paths are relative to 04_cad/workbench; the book's base is book/
    body = body.replace('src="../', 'src="../04_cad/')
    return f'<div class="kit">{body}</div><div style="break-after:page"></div>'


def render(html, pdf, plain, js):
    src = pdf.with_suffix(".html")
    src.write_text(html)
    subprocess.run(["node", str(js), str(src), str(pdf), "1" if plain else "0"], check=True)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--out", default=str(HERE), help="output folder (default: this folder)")
    ap.add_argument("--version", default=None, help="version line for the covers")
    a = ap.parse_args()
    out = pathlib.Path(a.out).resolve()
    out.mkdir(parents=True, exist_ok=True)
    ver = a.version or version_line()
    base = f'<base href="{HERE.as_uri()}/">'
    css = (KIT / "kit.css").read_text() + "\n" + (HERE / "book.css").read_text()
    pages = (HERE / "pages.html").read_text().replace("<!--KIT-->", kit_html())
    tmp = out / ".build"
    tmp.mkdir(exist_ok=True)
    js = tmp / "print_pdf.js"
    js.write_text(PRINT_JS)
    try:
        n = None
        for _ in range(2):      # first pass counts the kit's pages, second fills them into the contents
            total = n or FIXED_BEFORE_KIT + 12
            kit_end = total - 2
            body = pages.replace("{{KIT_END}}", str(kit_end)).replace("{{NEXT}}", str(kit_end + 1))
            html = (f'<!DOCTYPE html><html><head><meta charset="utf-8"><title>Project Samara: presentation book</title>'
                    f'{base}<style>{css}</style></head><body>{body}</body></html>')
            render(html, tmp / "body.pdf", False, js)
            n = len(pdfium.PdfDocument(str(tmp / "body.pdf")))
        cov = (HERE / "cover.html").read_text().replace("{{VERSION}}", ver).replace("<head>", "<head>" + base, 1)
        render(cov, tmp / "cover.pdf", True, js)
        bodyd, covd = pdfium.PdfDocument(str(tmp / "body.pdf")), pdfium.PdfDocument(str(tmp / "cover.pdf"))
        doc = pdfium.PdfDocument.new()
        doc.import_pages(covd, [0])
        doc.import_pages(bodyd, list(range(1, n - 1)))
        doc.import_pages(covd, [1])
        doc.save(str(out / f"{NAME}.pdf"))
        total = len(doc)
        for d in (doc, bodyd, covd):
            d.close()
    finally:
        for f in tmp.iterdir():
            f.unlink()
        tmp.rmdir()
    print("wrote", out / f"{NAME}.pdf", f"({total} pages; kit on pages {FIXED_BEFORE_KIT + 1}-{total - 2}; "
          f"{(total + 1) // 2} sleeves double-sided)")


if __name__ == "__main__":
    main()
