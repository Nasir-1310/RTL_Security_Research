"""Build dist/secaudit_lab_bundle.zip: everything the lab PC needs to run labpc/run_lab.sh."""
import pathlib, zipfile

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "dist" / "secaudit_lab_bundle.zip"
INCLUDE = ["secpipe", "specs", "tests", "labpc", "analysis", "jobs", "n4", "report/research_report.md",
           "external/SecRTL-Gen", "external/HardSecBench/data/HardSecBench_Data.zip", "external/HardSecBench/README.md",
           "external/HardSecBench/LICENSE"]
SKIP_PARTS = {".git", "__pycache__", "results", ".venv", "dist"}


def files():
    for inc in INCLUDE:
        p = ROOT / inc
        if p.is_file():
            yield p
        elif p.is_dir():
            for f in sorted(p.rglob("*")):
                if f.is_file() and not (SKIP_PARTS & set(f.relative_to(ROOT).parts)) and f.suffix != ".pyc":
                    yield f


if __name__ == "__main__":
    OUT.parent.mkdir(exist_ok=True)
    n = 0
    with zipfile.ZipFile(OUT, "w", zipfile.ZIP_DEFLATED) as z:
        for f in files():
            z.write(f, "RTL_SecAudit/" + f.relative_to(ROOT).as_posix()); n += 1
    print(f"{OUT}  files={n}  size={OUT.stat().st_size/1e6:.1f} MB")
