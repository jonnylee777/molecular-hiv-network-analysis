"""Compile the report twice, keeping build artifacts out of the source tree."""

import shutil
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def main():
    compiler = shutil.which("pdflatex")
    if compiler is None:
        raise SystemExit("Install a LaTeX distribution providing pdflatex, then retry.")
    source = ROOT / "report" / "4106_Final_Report"
    build = ROOT / "tmp" / "pdfs"
    output = ROOT / "output" / "pdf"
    build.mkdir(parents=True, exist_ok=True)
    output.mkdir(parents=True, exist_ok=True)
    command = [
        compiler,
        "-interaction=nonstopmode",
        "-halt-on-error",
        f"-output-directory={build}",
        "main.tex",
    ]
    for _ in range(2):
        result = subprocess.run(command, cwd=source, text=True, capture_output=True)
        if result.returncode:
            print(result.stdout[-6000:])
            print(result.stderr)
            raise SystemExit(f"Report build failed. Details: {build / 'main.log'}")
    log = (build / "main.log").read_text(errors="replace")
    if "undefined references" in log or "multiply defined" in log:
        raise SystemExit(f"Resolve report reference warnings in {build / 'main.log'}")
    target = output / "molecular-network-analysis.pdf"
    shutil.copy2(build / "main.pdf", target)
    print(f"Built {target}")


if __name__ == "__main__":
    main()
