"""Build the printable workbench kit: WORKBENCH_KIT.md -> .html -> .pdf.

    python 04_cad/workbench/build_pdf.py [--out DIR]

Needs the Python `markdown` package and Node.js with Playwright (Chromium) for the PDF step.
Images are referenced relative to this folder (../print, ../species, ../hybrid).
"""
import argparse
import pathlib
import subprocess
import markdown

HERE = pathlib.Path(__file__).resolve().parent
NAME = "Project_Samara_printed_test_kit"

PRINT_JS = r"""
const { chromium } = require('playwright');
(async () => {
  const [html, pdf] = process.argv.slice(2);
  const b = await chromium.launch();
  const p = await b.newPage();
  await p.goto('file://' + html, { waitUntil: 'networkidle' });
  await p.pdf({ path: pdf, preferCSSPageSize: true, printBackground: true,
    displayHeaderFooter: true, headerTemplate: '<span></span>',
    footerTemplate: '<div style="font-family:Inter,Arial,sans-serif;font-size:7px;color:#666;width:100%;padding:0 0.6in;display:flex;justify-content:space-between"><span>Project Samara · printed test kit · workbench reference</span><span>page <span class="pageNumber"></span> of <span class="totalPages"></span></span></div>' });
  await b.close();
})();
"""


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--out", default=str(HERE), help="output folder (default: this folder)")
    a = ap.parse_args()
    out = pathlib.Path(a.out).resolve()
    out.mkdir(parents=True, exist_ok=True)
    body = markdown.markdown((HERE / "WORKBENCH_KIT.md").read_text(), extensions=["tables", "fenced_code", "md_in_html"])
    css = (HERE / "kit.css").read_text()
    html = (f'<!DOCTYPE html><html><head><meta charset="utf-8"><title>Project Samara: printed test kit</title>'
            f'<base href="{HERE.as_uri()}/"><style>{css}</style></head><body>{body}</body></html>')
    html_path = out / f"{NAME}.html"
    html_path.write_text(html)
    js = out / ".print_pdf.js"
    js.write_text(PRINT_JS)
    try:
        subprocess.run(["node", str(js), str(html_path), str(out / f"{NAME}.pdf")], check=True)
    finally:
        js.unlink()
    print("wrote", out / f"{NAME}.pdf")


if __name__ == "__main__":
    main()
