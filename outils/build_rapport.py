"""Construit le rapport : rapport.src.md -> rapport.md -> rapport.html -> rapport.pdf.

Les directives {{include chemin langage [from="regex"] [to="regex"]}} insèrent
le contenu des artefacts (chemin relatif à la racine du projet) dans un bloc
de code : le code cité dans le rapport est ainsi toujours celui des fichiers.
Usage : python outils/build_rapport.py
"""
import re
import shlex
import subprocess
from pathlib import Path

import markdown

ROOT = Path(__file__).resolve().parent.parent
RAPPORT = ROOT / "rapport"
INCLUDE = re.compile(r"^\{\{include (.+?)\}\}$", re.MULTILINE)
BROWSERS = [r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
            r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
            r"C:\Program Files\Google\Chrome\Application\chrome.exe"]

CSS = """
body { font-family: "Segoe UI", Helvetica, Arial, sans-serif; font-size: 10.5pt; line-height: 1.45;
       max-width: 1050px; margin: 2em auto; color: #222; }
h1 { font-size: 20pt; border-bottom: 3px solid #1f4e8c; padding-bottom: .2em; }
h2 { font-size: 15pt; color: #1f4e8c; border-bottom: 1px solid #ccd; margin-top: 1.6em; page-break-after: avoid; }
h3 { font-size: 12pt; color: #1f4e8c; page-break-after: avoid; }
table { border-collapse: collapse; margin: .8em 0; font-size: 9.5pt; width: 100%; }
th, td { border: 1px solid #bbc; padding: 4px 7px; vertical-align: top; }
th { background: #eef2f8; }
pre { background: #f6f8fa; border: 1px solid #dde; padding: .7em; font-size: 8.3pt; line-height: 1.3;
      white-space: pre-wrap; word-break: break-word; }
code { font-family: Consolas, "Courier New", monospace; }
p code, li code, td code { background: #f0f2f5; padding: 0 3px; border-radius: 3px; }
img { max-width: 100%; max-height: 23cm; width: auto; height: auto; display: block; margin: 1em auto;
      page-break-inside: avoid; }
hr { border: none; border-top: 1px solid #ccd; }
@media print { body { margin: 0; max-width: none; } pre, table { page-break-inside: auto; } }
"""


def expand(text: str) -> str:
    def repl(match):
        args = shlex.split(match.group(1))
        path, lang = args[0], (args[1] if len(args) > 1 and "=" not in args[1] else "")
        opts = dict(a.split("=", 1) for a in args[1:] if "=" in a)
        content = (ROOT / path).read_text(encoding="utf-8").replace("\r\n", "\n")
        if "from" in opts:
            content = content[re.search(opts["from"], content, re.MULTILINE).start():]
        if "to" in opts:
            content = content[:re.search(opts["to"], content, re.MULTILINE).start()]
        content = content.rstrip("\n")
        fence = "````" if "```" in content else "```"
        return f"*Fichier `{path}`*\n\n{fence}{lang}\n{content}\n{fence}"
    return INCLUDE.sub(repl, text)


def main():
    md = expand((RAPPORT / "rapport.src.md").read_text(encoding="utf-8"))
    (RAPPORT / "rapport.md").write_text(md, encoding="utf-8")
    body = markdown.markdown(md, extensions=["tables", "fenced_code", "toc", "sane_lists"])
    html = ("<!DOCTYPE html>\n<html lang=\"fr\"><head><meta charset=\"utf-8\">"
            "<title>Du RGPD aux user stories — BiblioVille</title>"
            f"<style>{CSS}</style></head><body>\n{body}\n</body></html>\n")
    html_path = RAPPORT / "rapport.html"
    html_path.write_text(html, encoding="utf-8")
    print("rapport.md et rapport.html générés")
    browser = next((b for b in BROWSERS if Path(b).exists()), None)
    if browser:
        pdf = RAPPORT / "rapport.pdf"
        subprocess.run([browser, "--headless", "--disable-gpu", "--no-pdf-header-footer",
                        f"--print-to-pdf={pdf}", html_path.as_uri()],
                       capture_output=True, timeout=180)
        print("rapport.pdf généré" if pdf.exists() else "échec de la génération du PDF")


if __name__ == "__main__":
    main()
