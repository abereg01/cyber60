#!/usr/bin/env python3
"""Workshop builder: checks <project>.yaml against itself and the guide, then writes site/<project>/index.html.

    python3 workshop/build.py knob          (from the CYBER60 folder; stdlib + PyYAML only)

The site is one static page. The step text is the project's own guide (markdown), converted here;
the parts, wires, checks and the 8-pin plug come from the YAML. Progress (checked boxes) lives in the
browser's localStorage, so nothing is written on the server.
"""
import html
import os
import re
import sys

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)  # CYBER60


def load(project):
    with open(os.path.join(HERE, f"{project}.yaml"), encoding="utf-8") as f:
        return yaml.safe_load(f)


# ── checks ───────────────────────────────────────────────────────────────

def check(d):
    """Return (errors, warnings). Errors stop the build."""
    errs, warns = [], []
    parts = d["parts"]

    def endpoint_ok(ref):
        part, _, pin = ref.partition(".")
        if part not in parts:
            return f"unknown part '{part}' in {ref}"
        if pin not in parts[part].get("pins", {}):
            return f"unknown pin '{pin}' on '{part}'"
        return None

    for w in d["wires"]:
        for end in (w["from"], w["to"]):
            e = endpoint_ok(end)
            if e:
                errs.append(f"wire {w['from']} -> {w['to']}: {e}")

    # Header: the board's H1..H8 meaning must match the plug's net for the same pin number.
    board_pins = parts["board"]["pins"]
    for n, plug in d["header_plug"]["pins"].items():
        meaning = board_pins[f"H{n}"].split(" ")[0]
        if plug["net"] != meaning:
            errs.append(f"plug pin {n} is {plug['net']}, board H{n} is {meaning}")
    if sorted(d["header_plug"]["pins"]) != list(range(1, 9)):
        errs.append("plug must have pins 1..8")

    # Safety: VBUS (5 V) may only reach the diode's cathode; pogo + may only reach the diode's anode.
    for w in d["wires"]:
        ends = {w["from"], w["to"]}
        if "board.H1" in ends and ends != {"board.H1", "diode.cathode"}:
            errs.append(f"VBUS (5 V) wired to {ends - {'board.H1'}}: only the diode is allowed")
        if "pogo_f.plus" in ends and ends != {"pogo_f.plus", "diode.anode"}:
            errs.append(f"pogo + wired to {ends - {'pogo_f.plus'}}: only the diode is allowed")

    # Supply range: anything on 3V3 must sit inside its part's supply_v.
    for w in d["wires"]:
        for end in (w["from"], w["to"]):
            part, _, pin = end.partition(".")
            if part == "board" and pin == "H3":  # 3V3
                other = w["to"] if end == w["from"] else w["from"]
                p2 = other.partition(".")[0]
                rng = parts.get(p2, {}).get("supply_v")
                if rng and not (rng[0] <= d["nets"]["3V3"]["v"] <= rng[1]):
                    errs.append(f"{p2} supply {rng} does not take 3V3")

    # Every guide step in the YAML must exist in the guide with the same title.
    guide_steps = {}
    with open(os.path.join(ROOT, d["guide"]), encoding="utf-8") as f:
        for m in re.finditer(r"^## (\d+)\. (.+)$", f.read(), re.M):
            guide_steps[m.group(1)] = m.group(2).strip()
    for num, s in d["steps"].items():
        if num not in guide_steps:
            errs.append(f"step {num} not in guide")
        elif guide_steps[num] != s["title"]:
            warns.append(f"step {num}: YAML title '{s['title']}' vs guide '{guide_steps[num]}'")
    named = set(PROBE_NAMES)
    for m in d["measurements"]:
        where = f"measurement {m['id']}"
        if str(m["step"]) not in d["steps"]:
            errs.append(f"{where}: unknown step {m['step']}")
        for end in (m["black"], m["red"]):
            ok = (end in named) or (end.startswith("H") and end[1:].isdigit() and 1 <= int(end[1:]) <= 8)
            if not ok:
                errs.append(f"{where}: unknown probe point '{end}'")
        if m["mode"] not in ("dc_volt", "diode", "ohm"):
            errs.append(f"{where}: unknown mode {m['mode']}")
        if m["power"] not in ("off", "usb", "dock", "xiao"):
            errs.append(f"{where}: unknown power state {m['power']}")
        if m["mode"] in ("diode", "ohm") and m["power"] != "off":
            errs.append(f"{where}: diode/ohm measurements only with power off (safety rule)")
        if m["expect"]["min"] >= m["expect"]["max"]:
            errs.append(f"{where}: expect min must be below max")
        if not m.get("source"):
            errs.append(f"{where}: every expected value needs a source")
    # Verification gaps are reported, not hidden.
    for k, p in parts.items():
        if p.get("open"):
            warns.append(f"{k}: {len(p['open'])} open item(s)")
    return errs, warns


# ── markdown (only what the guide uses) ──────────────────────────────────

def inline(s):
    s = html.escape(s, quote=False)
    s = re.sub(r"!\[([^\]]*)\]\(([^)]+)\)", lambda m: f'<img alt="{m.group(1)}" src="{fix_src(m.group(2))}">', s)
    s = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", r'<a href="\2">\1</a>', s)
    s = re.sub(r"`([^`]+)`", r"<code>\1</code>", s)
    s = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", s)
    return s


def fix_src(src):
    # The guide writes img/x.svg relative to its own folder; the site serves it at knob/guide/img/x.svg.
    if src.startswith("img/"):
        return "knob/guide/" + src
    if src.startswith("../../tools/"):  # guide image lives in CYBER60/tools/, served at /tools/
        return src[6:]
    return src


def md_to_html(text, key):
    out, lines, i = [], text.split("\n"), 0
    n_check = 0
    while i < len(lines):
        ln = lines[i]
        if not ln.strip():
            i += 1
            continue
        if re.match(r"^---+\s*$", ln):
            out.append("<hr>")
        elif m := re.match(r"^(#{1,3}) (.+)$", ln):
            lvl = len(m.group(1)) + 1
            out.append(f"<h{lvl}>{inline(m.group(2))}</h{lvl}>")
        elif ln.startswith("|") and i + 1 < len(lines) and re.match(r"^\|[-| :]+\|$", lines[i + 1].strip()):
            rows = []
            while i < len(lines) and lines[i].startswith("|"):
                rows.append([c.strip() for c in lines[i].strip().strip("|").split("|")])
                i += 1
            head, body = rows[0], rows[2:]
            t = "<table><thead><tr>" + "".join(f"<th>{inline(c)}</th>" for c in head) + "</tr></thead><tbody>"
            t += "".join("<tr>" + "".join(f"<td>{inline(c)}</td>" for c in r) + "</tr>" for r in body)
            out.append(t + "</tbody></table>")
            continue
        elif ln.startswith("> "):
            buf = []
            while i < len(lines) and lines[i].startswith(">"):
                buf.append(lines[i].lstrip("> ").rstrip())
                i += 1
            out.append("<blockquote>" + inline(" ".join(buf)) + "</blockquote>")
            continue
        elif re.match(r"^(\s*[-*]|\s*\d+\.) ", ln):
            ordered = bool(re.match(r"^\s*\d+\.", ln))
            tag = "ol" if ordered else "ul"
            items = []
            while i < len(lines) and re.match(r"^(\s*[-*]|\s*\d+\.)\s", lines[i]):
                text_ = re.sub(r"^\s*([-*]|\d+\.)\s+", "", lines[i])
                i += 1
                while i < len(lines) and lines[i].startswith("   ") and lines[i].strip() and not re.match(r"^\s*(\d+\.|[-*])\s", lines[i]):
                    text_ += " " + lines[i].strip()
                    i += 1
                box = ""
                if m := re.match(r"^\[( |x)\] ?(.*)$", text_):
                    n_check += 1
                    checked = " checked" if m.group(1) == "x" else ""
                    box = f'<input type="checkbox" data-k="{key}:{n_check}"{checked}> '
                    text_ = m.group(2)
                items.append(f"<li>{box}{inline(text_)}</li>")
            out.append(f"<{tag}>" + "".join(items) + f"</{tag}>")
            continue
        elif ln.startswith("!["):
            out.append(f'<p class="fig">{inline(ln.strip())}</p>')
        else:
            buf = [ln.strip()]
            i += 1
            while i < len(lines) and lines[i].strip() and not re.match(r"^(#|\||>|!\[|\s*[-*]\s|\s*\d+\.\s|---)", lines[i]):
                buf.append(lines[i].strip())
                i += 1
            out.append(f"<p>{inline(' '.join(buf))}</p>")
            continue
        i += 1
    return "\n".join(out)


def guide_sections(d):
    with open(os.path.join(ROOT, d["guide"]), encoding="utf-8") as f:
        text = f.read()
    sec = {}
    for m in re.finditer(r"^## (\d+)\. .+?\n(.*?)(?=^## |\Z)", text, re.M | re.S):
        body = m.group(2)
        for phrase in d.get("hide_guide_lines", {}).get(m.group(1), []):
            body = hide_item(body, phrase)
        sec[m.group(1)] = body
    return sec


def hide_item(body, phrase):
    """Drop the checklist item containing `phrase` and its indented sub-lines (the panel above replaces them)."""
    out, skipping = [], False
    for ln in body.split("\n"):
        if re.match(r"^\s*(\d+\.|-) \[", ln):
            skipping = phrase in ln
            if skipping:
                out.append("- [ ] Gör mätningarna ovan och kryssa i när värdena stämmer.")
                continue
        elif skipping and (ln.startswith(" ") or not ln.strip()):
            continue
        else:
            skipping = False
        out.append(ln)
    return "\n".join(out)


# ── page ─────────────────────────────────────────────────────────────────

CSS = """
body{font:16px/1.5 system-ui,sans-serif;margin:0;background:#f6f7f9;color:#1d2330}
header{background:#1d2330;color:#fff;padding:12px 16px;position:sticky;top:0;z-index:2}
header h1{font-size:18px;margin:0}
nav{position:fixed;top:52px;left:0;bottom:0;width:260px;overflow:auto;background:#fff;border-right:1px solid #dde1e7;padding:8px}
nav a{display:block;padding:6px 8px;border-radius:6px;color:#1d2330;text-decoration:none;font-size:14px}
nav a.on{background:#e6eefc;font-weight:600}
nav a .pg{float:right;color:#6b7585;font-size:12px}
main{margin:16px 16px 60px 276px;max-width:860px}
section.step{display:none;background:#fff;border:1px solid #dde1e7;border-radius:10px;padding:16px 20px}
section.step.on{display:block}
.panel{background:#fafbfd;border:1px solid #e3e7ee;border-radius:8px;padding:10px 14px;margin:12px 0;font-size:14px}
.panel h4{margin:0 0 6px;font-size:14px}
table{border-collapse:collapse;width:100%;font-size:14px;margin:8px 0}
th,td{border:1px solid #dde1e7;padding:4px 6px;text-align:left;vertical-align:top}
th{background:#f0f3f7}
img{max-width:100%;height:auto;background:#fff}
.gallery{display:grid;grid-template-columns:repeat(auto-fit,minmax(280px,1fr));gap:12px;margin:12px 0}
.gallery figure{margin:0;background:#fafbfd;border:1px solid #e3e7ee;border-radius:8px;padding:6px}
.meters .meter{border-top:1px solid #e3e7ee;padding-top:10px;margin-top:10px}
.meters h3{font-size:16px;margin:4px 0}
.meters img{max-width:100%;height:auto;display:block;margin:6px 0}
.badge{display:inline-block;background:#e6eefc;color:#1d2330;border-radius:999px;padding:2px 10px;font-size:12px;font-weight:600}
.note,.src{font-size:13px;color:#4a5566}
.gallery figcaption{font-size:13px;color:#4a5566;margin-top:4px}
p.fig{text-align:center}
code{background:#eef1f5;padding:0 4px;border-radius:4px}
.warn{color:#8a5a00}.ok{color:#17693a}
.tests li{margin:4px 0}
input[type=checkbox]{transform:scale(1.2);margin-right:6px}
.tabs a{margin-right:12px}
@media (max-width:800px){nav{position:static;width:auto;border:0}main{margin:12px}}
"""

JS = """
const steps=[...document.querySelectorAll('section.step')];
function show(id){
  steps.forEach(s=>s.classList.toggle('on',s.id===id));
  document.querySelectorAll('nav a[data-s]').forEach(a=>a.classList.toggle('on',a.dataset.s===id));
  history.replaceState(null,'','#'+id); window.scrollTo(0,0);
}
document.querySelectorAll('nav a[data-s]').forEach(a=>a.onclick=e=>{e.preventDefault();show(a.dataset.s)});
document.querySelectorAll('input[data-k]').forEach(cb=>{
  const k='cyber60:'+cb.dataset.k; cb.checked=localStorage.getItem(k)==='1';
  cb.onchange=()=>{localStorage.setItem(k,cb.checked?'1':'0'); progress();};
});
function progress(){
  steps.forEach(s=>{
    const all=s.querySelectorAll('input[data-k]'), done=[...all].filter(c=>c.checked).length;
    const pg=document.querySelector('nav a[data-s="'+s.id+'"] .pg');
    if(pg) pg.textContent = all.length? done+'/'+all.length : '';
  });
}
progress();
const want=location.hash.slice(1); show(steps.some(s=>s.id===want)?want:steps[0].id);
"""


PROBE_NAMES = {  # named probe points, in words a beginner can find
    "diode_anode": "dioden, änden utan rand (anoden)",
    "diode_cathode": "dioden, randänden (katoden)",
    "bat_plus_wire": "batteritrådens + (den som ska bli +)",
    "bat_minus_wire": "batteritrådens − (den som ska bli −)",
    "pogo_ring_plus": "pogo + i ratten (efter dioden)",
    "dock_pogo_plus": "dockans pogo + (hanen)",
    "dock_pogo_minus": "dockans pogo − (hanen)",
    "xiao_5v": "XIAO:ns stift 5V",
    "xiao_gnd": "XIAO:ns stift GND",
}
PART_SHORT = {"board": "Kortets", "tmag": "Sensorns", "drv": "DRV2605L:s", "lra": "Motorns", "switch": "Brytarens",
              "diode": "Dioden", "pogo_f": "Pogo-honans", "pogo_m": "Pogo-hanens", "lipo": "Batteriets"}
PIN_SHORT = {"H1": "stift 1 (VBUS)", "H2": "stift 2 (GND)", "H3": "stift 3 (3,3 V)", "H4": "stift 4 (knappen)",
             "H5": "stift 5 (oanvänd)", "H6": "stift 6 (SDA)", "H7": "stift 7 (SCL)", "H8": "stift 8 (sensorns INT)",
             "plus": "+", "minus": "−", "anode": "anoden", "cathode": "katoden (randen)", "COM": "COM", "NO": "NO",
             "VCC": "3V3", "GND": "GND", "SDA": "SDA", "SCL": "SCL", "INT": "INT", "QWIIC_OUT": "Qwiic-utgången",
             "QWIIC": "Qwiic-ingången", "MOTOR+": "motorns +", "MOTOR-": "motorns −", "pad_a": "ena kontaktytan",
             "pad_b": "andra kontaktytan", "BAT+": "BAT+", "BAT-": "BAT−"}


def said(ref):
    """'board.H1' -> 'Kortets stift 1 (VBUS)' ; 'diode.cathode' -> 'Dioden, katoden (randen)'."""
    if ref in PROBE_NAMES:
        return PROBE_NAMES[ref]
    part, _, pin = ref.partition(".")
    head = PART_SHORT.get(part, part)
    return f"{head} {PIN_SHORT.get(pin, pin)}".replace("  ", " ")


DOCK_PICTURE = {
    "xiao_5v": "Bilden är guidens egen kopplingsbild. Svart sond på XIAO:ns GND, röd på XIAO:ns 5V (dra inte i USB-C-uttaget).",
    "dock_pogo_in_dock": "Bilden är guidens egen kopplingsbild. Svart sond på dockans pogo −, röd på dockans pogo +. Pogo-hanen sitter i dockan.",
}
MODE_NAME = {"dc_volt": "Spänning (V⎓)", "diode": "Diod (►|)", "ohm": "Motstånd (Ω)"}
POWER_TXT = {"off": ("STRÖM AV", "Allt urdraget. Ingen USB, ingen dock, inget batteri inkopplat."),
             "usb": ("USB I KORTET", "USB-C i ratt-kortet. Dockan ej inkopplad."),
             "dock": ("DOCKAN PÅ", "Dockan strömsatt (USB i dockan). USB ur ratten."),
             "xiao": ("BARA XIAO:N", "Bara USB-C i XIAO:n i dockan. Ratten ej inkopplad.")}


def meter_panel(num, d):
    """The multimeter guide for one step: the basics once (step 4), then each measurement with its picture."""
    out = []
    if num == "4":
        out.append('<div class="meter"><h3>Multimetern, steg för steg</h3>'
                   '<img loading="lazy" src="knob/meter/basics.svg" alt="Multimeterns delar">'
                   '<p class="note">Du har en multimeter men har aldrig mätt med den. Den här bilden är en '
                   'generisk skiss: din meter kan se lite annorlunda ut. Läs även meterns egen manual för '
                   'hur du väljer läge.</p></div>')
    for m in d["measurements"]:
        if str(m["step"]) != num:
            continue
        pw, pwt = POWER_TXT[m["power"]]
        art = os.path.join(ROOT, "workshop", "site", "knob", "meter", f"m-{m['id']}.svg")
        img = f'<img loading="lazy" src="knob/meter/m-{m["id"]}.svg" alt="{html.escape(m["title"])}">' if os.path.exists(art) else ""
        if m["id"] in DOCK_PICTURE:  # no generic sketch for the dock: the guide's own wiring picture shows the points
            img = (f'<img loading="lazy" src="knob/guide/img/dockan.svg" alt="Dockans kopplingsbild från guiden">'
                   f'<p class="note">{DOCK_PICTURE[m["id"]]}</p>')
        items = "".join(f"<li>{html.escape(x)}</li>" for x in m["if_wrong"])
        out.append(
            f'<div class="meter"><h3>Mät: {html.escape(m["title"])}</h3>'
            f'<p><span class="badge">{pw}</span> <span class="badge">{MODE_NAME[m["mode"]]}</span> {html.escape(pwt)}</p>'
            f'{img}'
            f'<p><strong>Förväntat:</strong> {html.escape(m["expect_text"])}</p>'
            f'<p><strong>Om värdet är fel:</strong></p><ul>{items}</ul>'
            f'<p class="src">Källa: {html.escape(m["source"])}</p></div>')
    if not out:
        return ""
    return '<div class="panel meters">' + "".join(out) + "</div>"


def gallery(num, s):
    """Pictures for one step: the step's own 3D views (from step_renders.py) plus the ones listed in the YAML."""
    figs = []
    if s.get("focus"):
        for view, cap in (("oblik", "Skrå vy. Det du monterar nu är i färg, det som redan sitter är blekt."),
                          ("uppifran", "Uppifrån, samma steg.")):
            src = f"knob/renders/wk-{num}-{view}.png"
            if os.path.exists(os.path.join(ROOT, src)):
                figs.append((src, cap))
    for im in s.get("images") or []:
        if os.path.exists(os.path.join(ROOT, im["src"])):
            figs.append((im["src"], im["caption"]))
    if not figs:
        return ""
    items = "".join(f'<figure><a href="{html.escape(src)}" target="_blank"><img loading="lazy" src="{html.escape(src)}" alt="{html.escape(cap)}"></a>'
                    f'<figcaption>{html.escape(cap)}</figcaption></figure>' for src, cap in figs)
    return f'<div class="gallery">{items}</div>'


def render(d, sec):
    parts, wires = d["parts"], d["wires"]
    pname = lambda ref: parts.get(ref.partition(".")[0], {}).get("name", ref)

    nav, secs = [], []
    for num, s in d["steps"].items():
        nav.append(f'<a href="#{num}" data-s="{num}">{num}. {html.escape(s["title"])}<span class="pg"></span></a>')
        body = md_to_html(sec.get(num, "*(Ingen guidetext för detta steg.)*"), f"{num}")
        panel = []
        if s["parts"]:
            items = "".join(f"<li>{html.escape(parts[p]['name'])}</li>" for p in s["parts"] if p in parts)
            panel.append(f'<div class="panel"><h4>Delar i detta steg</h4><ul>{items}</ul></div>')
        mine = [w for w in wires if w.get("step") == int(num)]
        if mine:
            rows = "".join(
                f"<tr><td>{html.escape(said(w['from']))}</td><td>{html.escape(said(w['to']))}</td>"
                f"<td>{html.escape(str(w.get('color','')))}</td><td>{w.get('len','')}</td>"
                f"<td>{html.escape(w.get('note',''))}</td></tr>" for w in mine)
            panel.append('<div class="panel"><h4>Trådar i detta steg</h4><table><thead><tr><th>Från</th><th>Till</th>'
                         '<th>Färg</th><th>mm</th><th>Notering</th></tr></thead><tbody>' + rows + '</tbody></table></div>')
        panel.append(meter_panel(num, d))
        gal = gallery(num, s)
        secs.append(f'<section class="step" id="{num}"><h2>{num}. {html.escape(s["title"])}</h2>'
                    + "".join(panel) + gal + body + "</section>")

    # Reference: all parts with buy + datasheet + verified/open
    prow = []
    for k, p in parts.items():
        ver = "".join(f"<li class='ok'>✔ {html.escape(v)}</li>" for v in p.get("verified", []))
        opn = "".join(f"<li class='warn'>⚠ {html.escape(v)}</li>" for v in p.get("open", []))
        ds = p.get("datasheet")
        ds = f'<a href="{html.escape(ds)}">datablad</a>' if ds and ds != "open" else "datablad: ej hämtat"
        prow.append(f"<tr><td>{html.escape(p['name'])}</td><td>{html.escape(str(p.get('buy','')))}</td>"
                    f"<td>{ds}</td><td><ul>{ver}{opn}</ul></td></tr>")
    plug = "".join(f"<tr><td>{n}</td><td>{html.escape(p['net'])}</td><td>{html.escape(p['source'])}</td></tr>"
                   for n, p in d["header_plug"]["pins"].items())
    allw = "".join(f"<tr><td>{html.escape(said(w['from']))}</td><td>{html.escape(said(w['to']))}</td><td>{html.escape(str(w.get('color','')))}</td>"
                   f"<td>{w.get('len','')}</td><td>{w.get('step','')}</td><td>{html.escape(w.get('note',''))}</td></tr>" for w in wires)
    nav.append('<a href="#ref" data-s="ref">Referens: delar, tråd, stift<span class="pg"></span></a>')
    secs.append('<section class="step" id="ref"><h2>Referens</h2>'
                '<h3>Delar och datablad</h3><table><thead><tr><th>Del</th><th>Köp</th><th>Datablad</th><th>Kontrollerat / öppet</th></tr></thead>'
                f'<tbody>{"".join(prow)}</tbody></table>'
                '<h3>8-polig kontakt (kapitel 10)</h3><table><thead><tr><th>Stift</th><th>Net</th><th>Trådar</th></tr></thead>'
                f'<tbody>{plug}</tbody></table>'
                '<h3>Alla trådar</h3><table><thead><tr><th>Från</th><th>Till</th><th>Färg</th><th>mm</th><th>Steg</th><th>Notering</th></tr></thead>'
                f'<tbody>{allw}</tbody></table></section>')

    return f"""<!doctype html><html lang="sv"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>{html.escape(d['title'])} – byggguide</title>
<style>{CSS}</style></head><body>
<header><h1>{html.escape(d['title'])} – byggguide (lokal kopia)</h1></header>
<nav>{''.join(nav)}</nav><main>{''.join(secs)}</main>
<script>{JS}</script></body></html>"""


def main():
    project = sys.argv[1] if len(sys.argv) > 1 else "knob"
    d = load(project)
    errs, warns = check(d)
    for w in warns:
        print("warn:", w)
    if errs:
        for e in errs:
            print("ERROR:", e)
        sys.exit(1)
    sec = guide_sections(d)
    out_dir = os.path.join(HERE, "site")
    os.makedirs(out_dir, exist_ok=True)
    for sub in ("knob/guide/img", "knob/img", "knob/renders", "tools/scene/img"):  # mount points for the image folders (docker bind mounts)
        os.makedirs(os.path.join(out_dir, sub), exist_ok=True)
    out = os.path.join(out_dir, "index.html") if project == "knob" else os.path.join(out_dir, f"{project}.html")
    with open(out, "w", encoding="utf-8") as f:
        f.write(render(d, sec))
    print(f"ok: {len(d['wires'])} wires, {len(d['steps'])} steps -> {out}")


if __name__ == "__main__":
    main()
