#!/usr/bin/env python3
"""Per-step 3D pictures from the knob's cached model (the same STLs the guide's renders use).

    python3 workshop/step_renders.py knob [--dry-run] [--only 5,6]

For every step in knob.yaml with `focus:` (paths relative to the model's case folder, globs allowed):
  * the step's focus parts are drawn in their own colour,
  * parts of earlier steps are drawn faded (what is already installed),
  * later steps are not drawn at all,
and rendered from two views with the clipsnag:local image (headless Chromium + three.js), the same
way knob/build.sh renders. Output: knob/renders/wk-<step>-<view>.png, served by the workshop site.

Needs: the model cache (run knob/build.sh model once if it is missing) and the clipsnag:local image.
"""
import glob
import json
import os
import subprocess
import sys

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
CYBER = os.path.dirname(HERE)
TOOLS = os.path.join(CYBER, "tools")
RENDERS = os.path.join(CYBER, "knob", "renders")
CASE = os.environ.get("KNOB_CASE", "/srv/mergerfs/pool/docker/appdata/zmk-west/.cache/knob/case")
CONTEXT_COLOUR = "#b9c1c9"
FOCUS_DEFAULT = "#9aa3ad"
VIEWS = [  # name, camera direction (same as the guide's steg-06 view), up
    ("oblik", [-0.62, -1.0, 0.85], None),
    ("uppifran", [0.0, -0.25, 1.0], None),
]
COLOURS = {  # cache file stem -> colour, for the parts the wiring model colours itself
    "red": "#c62828", "black": "#1b1b1b", "blue": "#1f5fbf", "yellow": "#e6c229", "white": "#ececec",
}


def expand(patterns):
    out = []
    for p in patterns:
        hits = sorted(glob.glob(os.path.join(CASE, p)))
        if not hits:
            sys.exit(f"no model file for {p} under {CASE}")
        out += hits
    return out


def electronics_style():
    """File name -> (colour, opacity) from the guide's own electronics render, so the new pictures match it."""
    with open(os.path.join(CASE, "spec-electronics.json")) as f:
        spec = json.load(f)
    return {os.path.basename(p["file"]): (p["color"], p.get("opacity")) for p in spec["parts"]}


STYLE = {}


def colour_of(path):
    stem = os.path.basename(path)
    if stem in STYLE:
        return STYLE[stem][0]
    if "_red" in stem or stem.endswith("red.stl"):
        return COLOURS["red"]
    if "_black" in stem:
        return COLOURS["black"]
    if "_blue" in stem:
        return COLOURS["blue"]
    if "_yellow" in stem:
        return COLOURS["yellow"]
    return FOCUS_DEFAULT


def rel(path):
    return "/out/" + os.path.relpath(path, CASE)


def spec_for(name, focus_files, context_files, view):
    parts = []
    for f in context_files:  # always-visible case parts keep the guide's style; earlier steps fade
        stem = os.path.basename(f)
        if stem in STYLE and stem in ("base.stl", "panel.stl"):
            col, op = STYLE[stem]
        else:
            col, op = colour_of(f), 0.3
        parts.append({"file": rel(f), "color": col, "opacity": op, "offset": [0, 0, 0]})
    parts += [{"file": rel(f), "color": colour_of(f), "offset": [0, 0, 0]} for f in focus_files]
    vname, vdir, vup = view
    v = {"dir": vdir, "zoom": 0.9, "name": f"wk-{name}-{vname}"}
    if vup:
        v["up"] = vup
    return {"out": "/renders", "bg": "#e9ecef", "exposure": 1.4, "shadowBias": -0.0004, "normalBias": 0.4,
            "size": [1400, 1100], "shadow": 150, "parts": parts, "views": [v]}


def main():
    args = sys.argv[1:]
    project = args.pop(0) if args and not args[0].startswith("--") else "knob"
    dry = "--dry-run" in args
    only = None
    if "--only" in args:
        only = set(args[args.index("--only") + 1].split(","))
    STYLE.update(electronics_style())
    with open(os.path.join(HERE, f"{project}.yaml"), encoding="utf-8") as f:
        d = yaml.safe_load(f)
    base = [f for f in expand(d["render"]["always"])]
    earlier = []  # focus files of earlier steps, in step order
    jobs = []
    for num, s in d["steps"].items():
        focus = s.get("focus")
        if not focus:
            continue
        files = expand(focus)
        if only is None or num in only:
            for vname, vdir, vup in VIEWS:
                jobs.append((num, files, base + earlier, (vname, vdir, vup)))
        earlier += files
    if not jobs:
        print("no steps with focus")
        return
    os.makedirs(RENDERS, exist_ok=True)
    for num, focus, ctx, view in jobs:
        name = f"{num}"
        spec = spec_for(name, focus, ctx, view)
        spec_name = f"spec-wk-{num}-{view[0]}.json"
        spec_path = os.path.join(CASE, spec_name)
        if dry:
            print(f"{spec_name}: {len(focus)} focus, {len(ctx)} context")
            continue
        with open(spec_path, "w") as f:
            json.dump(spec, f)
        cmd = ["docker", "run", "--rm", "--network", "host", "--user", f"{os.getuid()}:{os.getgid()}", "-e", "HOME=/tmp",
               "-v", f"{TOOLS}:/t:ro", "-v", f"{CASE}:/out", "-v", f"{RENDERS}:/renders", "-w", "/app",
               "clipsnag:local", "node", "/t/render.js", f"/out/{spec_name}"]
        r = subprocess.run(cmd, capture_output=True, text=True)
        tail = [ln for ln in (r.stdout + r.stderr).splitlines() if ln.startswith("wrote") or "rror" in ln]
        print(f"step {num} {view[0]}: rc={r.returncode} {' '.join(tail[-1:])}")


if __name__ == "__main__":
    main()
