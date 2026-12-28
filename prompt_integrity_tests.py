import argparse, ast, hashlib, pathlib, re, sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
# file name -> starting line of its string literal in SARA_code.py (from --list)
MAPPING = {"detection.md": 18, "mild_drift.md": 79,
           "moderate_contamination.md": 127, "deep_seeding.md": 179}

def literals(path):
    tree = ast.parse(path.read_text(encoding="utf-8"))
    return {n.lineno: n.value for n in ast.walk(tree)
            if isinstance(n, ast.Constant) and isinstance(n.value, str)
            and len(n.value) >= 100}

def fix(text):
    return text.replace("Dryad", "Dyad").replace("dryad", "dyad")

def main():
    p = argparse.ArgumentParser()
    p.add_argument("--source", type=pathlib.Path, required=True)
    p.add_argument("--list", action="store_true")
    p.add_argument("--extract", action="store_true")
    a = p.parse_args()
    found = literals(a.source)
    if a.list:
        for line, s in sorted(found.items()):
            print(line, len(s), repr(s[:80]))
        return 0
    failed = False
    for name, line in MAPPING.items():
        if line not in found:
            sys.exit(f"MAPPING not set or wrong for {name}")
        expected = fix(found[line]).encode("utf-8")
        target = ROOT / "prompts" / name
        if a.extract:
            target.parent.mkdir(exist_ok=True)
            target.write_bytes(expected)
        ok = target.is_file() and target.read_bytes() == expected
        failed |= not ok
        print(name, "PASS" if ok else "FAIL", hashlib.sha256(expected).hexdigest())
    for f in ROOT.rglob("*.md"):
        if re.search("dryad", f.read_text(encoding="utf-8"), re.I):
            failed = True
            print("FAIL old term in", f.relative_to(ROOT))
    return int(failed)

if __name__ == "__main__":
    sys.exit(main())
