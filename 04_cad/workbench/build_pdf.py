"""Build the printable workbench kit: covers.html + WORKBENCH_KIT.md -> one .pdf.

    python 04_cad/workbench/build_pdf.py [--out DIR] [--version TEXT]

The PDF is: front cover, the kit pages (numbered 1..n in their footer, as the
contents table counts them), and a plain back cover. Every page leaves a wider
left margin for hole punching or spiral binding (single-sided printing).

Needs the Python `markdown` and `pypdfium2` packages and Node.js with Playwright (Chromium) for the PDF step.
Images are referenced relative to this folder (../print, ../species, ../hybrid).
"""
import argparse
import pathlib
import subprocess
import markdown
import pypdfium2 as pdfium

HERE = pathlib.Path(__file__).resolve().parent
NAME = "Project_Samara_printed_test_kit"
VERSION = "1.2 · 2026-12-16 · built from main at 89c4a55"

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
    footerTemplate: '<div style="font-family:Inter,Arial,sans-serif;font-size:7px;color:#666;width:100%;padding:0 0.6in 0 1.1in;display:flex;justify-content:space-between"><span>Project Samara · printed test kit · workbench reference</span><span>page <span class="pageNumber"></span> of <span class="totalPages"></span></span></div>' });
  await b.close();
})();
"""


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--out", default=str(HERE), help="output folder (default: this folder)")
    ap.add_argument("--version", default=VERSION, help="version line for the covers")
    a = ap.parse_args()
    out = pathlib.Path(a.out).resolve()
    out.mkdir(parents=True, exist_ok=True)
    body = markdown.markdown((HERE / "WORKBENCH_KIT.md").read_text(), extensions=["tables", "fenced_code", "md_in_html"])
    css = (HERE / "kit.css").read_text()
    base = f'<base href="{HERE.as_uri()}/">'
    kit_html = (f'<!DOCTYPE html><html><head><meta charset="utf-8"><title>Project Samara: printed test kit</title>'
                f'{base}<style>{css}</style></head><body>{body}</body></html>')
    cov_html = (HERE / "covers.html").read_text().replace("{{VERSION}}", a.version).replace("<head>", "<head>" + base, 1)
    tmp = out / ".build"
    tmp.mkdir(exist_ok=True)
    js = tmp / "print_pdf.js"
    js.write_text(PRINT_JS)
    try:
        for name, html, plain in (("kit", kit_html, "0"), ("covers", cov_html, "1")):
            (tmp / f"{name}.html").write_text(html)
            subprocess.run(["node", str(js), str(tmp / f"{name}.html"), str(tmp / f"{name}.pdf"), plain], check=True)
        kit, cov = pdfium.PdfDocument(str(tmp / "kit.pdf")), pdfium.PdfDocument(str(tmp / "covers.pdf"))
        doc = pdfium.PdfDocument.new()
        doc.import_pages(cov, [0])
        doc.import_pages(kit)
        doc.import_pages(cov, [1])
        doc.save(str(out / f"{NAME}.pdf"))
        n = len(doc)
        for d in (doc, kit, cov):
            d.close()
    finally:
        for f in tmp.iterdir():
            f.unlink()
        tmp.rmdir()
    print("wrote", out / f"{NAME}.pdf", f"({n} pages: cover, {n - 2} kit pages, back cover)")


if __name__ == "__main__":
    main()
