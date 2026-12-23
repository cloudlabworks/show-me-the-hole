"""Show me the hole: one question, stock first, custom plug if nothing fits.

  python3 fit.py decide --fixture wall-plug-1 --d 4 --d-source "about 4 mm, estimated from photo" --out build/a
  python3 fit.py decide --fixture example-3.5 --example --d 3.5 --d-source "example value" --out build/x
  python3 fit.py rebuild --record build/x/fit.json --out build/b

Cosmetic hole cover only. Nothing here claims a plug fits: fit_status stays
"untested" until someone pushes a printed plug into the hole.
"""
import argparse
import hashlib
import json
import math
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
MODEL = HERE / "plug.scad"
STOCK = HERE / "stock.json"
QUESTION = "About how wide is the hole, in mm? A rough number from a photo is fine."
D_MIN, D_MAX = 3.0, 5.0          # plug.scad assert range
STEM_TOL = 0.25                  # stock stem within this of the needed stem counts as a match
FIT_ALLOWANCE = 0.0              # plug.scad default; stem = d - fit_allowance


def sha256(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def load_stock(path=STOCK):
    return json.loads(Path(path).read_text())


def decide(d, stock, allowance=FIT_ALLOWANCE):
    """Return (decision, matched_part_or_None). decision: stock | custom | unsupported."""
    if not (isinstance(d, (int, float)) and math.isfinite(d) and d > 0):
        raise ValueError("Hole diameter must be a positive number of mm.")
    stem_needed = d - allowance
    for part in stock["parts"]:
        if abs(part["stem_mm"] - stem_needed) <= STEM_TOL:
            return "stock", part
    if D_MIN <= d <= D_MAX:
        return "custom", None
    return "unsupported", None


def render(scad, d, allowance, stl, openscad):
    exe = openscad or shutil.which("openscad")
    if not exe:
        return "not_run_no_openscad"
    subprocess.run([exe, "-D", f"d={d!r}", "-D", f"fit_allowance={allowance!r}",
                    "-o", str(stl), str(scad)], check=True, timeout=120)
    if not stl.is_file() or not stl.stat().st_size:
        raise RuntimeError("OpenSCAD wrote no mesh.")
    return "rendered"


def write_out(out, build):
    out = Path(out)
    if out.exists():
        sys.exit(f"{out} already exists; pick a new directory.")
    out.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=out.parent) as tmp:
        res = Path(tmp) / "r"
        res.mkdir()
        build(res)
        res.rename(out)


def cmd_decide(a):
    d = a.d if a.d is not None else float(input(QUESTION + " "))
    stock = load_stock()
    decision, part = decide(d, stock, a.fit_allowance)
    label = "EXAMPLE (not a real hole)" if a.example else "real hole"
    record = {
        "schema_version": 2,
        "fixture": a.fixture,
        "example": bool(a.example),
        "question": QUESTION,
        "d": d,
        "d_source": a.d_source,
        "fit_allowance": a.fit_allowance,
        "decision": decision,
        "stock_checked": stock["source"],
        "stock_part": part,
        "fit_status": "untested",
        "stem_held": None,
        "sizes_not_held": [],
        "artifacts": {},
    }

    def build(res):
        if decision == "custom":
            scad = res / "plug.scad"
            shutil.copyfile(MODEL, scad)
            record["plug_scad_sha256"] = sha256(scad)
            record["render"] = render(scad, d, a.fit_allowance, res / "plug.stl", a.openscad)
            for f in sorted(res.iterdir()):
                record["artifacts"][f.name] = sha256(f)
        (res / "fit.json").write_text(json.dumps(record, indent=2) + "\n")

    write_out(a.out, build)
    if decision == "stock":
        print(f"[{label}] d = {d} mm -> BUY STOCK: {part['name']} ({part['cap_mm']:g} x {part['stem_mm']:g} mm, "
              f"cap x stem), listing {part['id']}. Cap is {part['cap_mm']:g} mm; compare with the caps next to it.")
    elif decision == "custom":
        print(f"[{label}] d = {d} mm -> no stock stem within {STEM_TOL} mm -> CUSTOM: plug.scad + fit record "
              f"in {a.out}. Fit untested.")
    else:
        print(f"[{label}] d = {d} mm -> outside {D_MIN:g}-{D_MAX:g} mm; this model does not cover it.")
    print(f"fit record: {Path(a.out) / 'fit.json'}")


def cmd_rebuild(a):
    rec = json.loads(Path(a.record).read_text())
    if rec.get("decision") != "custom":
        sys.exit("Record is not a custom plug; nothing to rebuild.")
    if sha256(MODEL) != rec["plug_scad_sha256"]:
        sys.exit("plug.scad here differs from the record's SHA-256; refusing to rebuild a different model.")

    def build(res):
        scad = res / "plug.scad"
        shutil.copyfile(MODEL, scad)
        out = dict(rec, rebuilt_from=str(a.record), artifacts={})
        out["render"] = render(scad, rec["d"], rec["fit_allowance"], res / "plug.stl", a.openscad)
        for f in sorted(res.iterdir()):
            out["artifacts"][f.name] = sha256(f)
        same = all(out["artifacts"].get(k) == v for k, v in rec["artifacts"].items())
        out["matches_record"] = same
        (res / "fit.json").write_text(json.dumps(out, indent=2) + "\n")
        label = "EXAMPLE (not a real hole)" if rec.get("example") else "real hole"
        if "plug.stl" in out["artifacts"] and "plug.stl" in rec["artifacts"]:
            what = "Same plug.scad and plug.stl as Owner A"
        else:
            what = "Same plug.scad and settings as Owner A (no STL rendered here, so mesh not compared)"
        print(f"[{label}] Owner B rebuilt d = {rec['d']} mm, fit_allowance = {rec['fit_allowance']} from the record. "
              f"{what}: {'YES' if same else 'NO'}. Fit untested.")

    write_out(a.out, build)


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)
    d = sub.add_parser("decide")
    d.add_argument("--fixture", required=True)
    d.add_argument("--d", type=float, help="Hole diameter estimate (mm); asked if omitted")
    d.add_argument("--d-source", required=True, help='e.g. "about 4 mm, estimated from photo"')
    d.add_argument("--example", action="store_true", help="Label this run as an example, not a real hole")
    d.add_argument("--fit-allowance", type=float, default=FIT_ALLOWANCE)
    d.add_argument("--out", required=True)
    d.add_argument("--openscad")
    r = sub.add_parser("rebuild")
    r.add_argument("--record", required=True)
    r.add_argument("--out", required=True)
    r.add_argument("--openscad")
    a = p.parse_args(argv)
    {"decide": cmd_decide, "rebuild": cmd_rebuild}[a.cmd](a)


if __name__ == "__main__":
    main()
