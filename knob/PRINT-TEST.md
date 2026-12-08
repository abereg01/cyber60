# Knob: test print 3 (2026-12-08)

Print these, one each, from `print/`. Do not scale them or add shrink/hole compensation (the files already have it).

| File | What changed |
|---|---|
| `knob-tray.stl` | Walls 2.3 mm taller (the top ring now sits flush). Battery pocket: 52 × 39.5 mm, walls to 12 mm, notch on the -x side. Print as before. |
| `knob-top-ring.stl` | Same shape, bosses longer to match the taller tray. |
| `knob-mid-frame.stl` | Press stops are now pins (Ø3.5, 1 mm up into the plate). |
| `knob-press-plate.stl` | Index holes for the pins (back pin 2 mm off-axis: fits one way round only). Post Ø49.9 for the bearing bore (was 49.5). Switch pocket 6.28 × 13.29 mm. |
| `knob-ring.stl` | **Print UPRIGHT now, not flipped.** Magnet side on the bed; the 3 poles (Ø2.6 × 3 mm) stand up from the top. Bearing seat 64.9 mm (was 65.45). No crush ribs. |
| `knob-ring-cap.stl` | 3 holes (Ø3.05) for the ring's poles. Print as before: joint face on the bed, dimple up. |
| `knob-bezel.stl` | Glass seat 49.06 mm (screen 48.98). 4 pads at 45/135/225/315°. **Glued** to the post top (no screws; decision 12-08). |
| `dock.stl` | Regenerated with the taller base. Print only if you want the dock matched to test print 3. |

Not changed, do not reprint: `knob-spring-shims.stl`, `dock-lid.stl`.

Glue: the bezel to the post top, and the bearing into the ring as before (epoxy, not CA near the shields).

Expected checks: tray walls flush with the top ring; the knob about 2.3 mm taller than test print 2; the press plate and mid frame indexed by the pins; the ring spins without the play it had before.
