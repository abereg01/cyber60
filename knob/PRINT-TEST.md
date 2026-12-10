# Knob: test print 4 (2026-12-10)

Print these, one each, from `print/`. Do not scale them or add shrink/hole compensation (the files already have it).

| File | What changed |
|---|---|
| `knob-tray.stl` | The 4 spring pillars are gone (the springs now stand in the mid frame). Nothing else. |
| `knob-mid-frame.stl` | A ring of **16 cups for keyboard springs** (Ø5.5 printed, 3 mm deep). The 4 big spring holes, their collars and the 2 stop pins are gone. The switch now sits **0.5 mm down in a 2 mm deep pocket**, 0.05 mm over its size (12.94 × 5.93): a push fit. |
| `knob-ring.stl` | **Print UPSIDE DOWN again** (the file lies that way): joint face on the bed, no supports. No poles; 3 key pockets (6.1 × 3.1, 2.5 deep) in the joint face. |
| `knob-ring-cap.stl` | 3 key pockets (1.5 deep) instead of the pole holes. Print as before: joint face on the bed, dimple up. |
| `knob-ring-keys.stl` | **New**: 4 keys 6 × 3 × 3.4 (3 + a spare). Flat. A key is 0.6 shorter than its two pockets together, so a sagged pocket ceiling can't hold the cap off. |
| `knob-bezel.stl` | **3 narrow pads** (3.5 wide, reaching 1.8 under the board's edge; were 4 × 8 wide reaching 0.6) placed where the board's back edge is bare, and a **relief for the USB-C** in the wall. Glued to the post as before, with the relief over the post's USB notch. |

Not changed, do not reprint: `knob-press-plate.stl` (its 4 old spring cups and 2 pin holes stay unused; 2 spring pairs stand right under the old cups), `knob-top-ring.stl`, `dock.stl`, `dock-lid.stl`. `knob-spring-shims.stl` is gone (the spring count is the tuning now).

## Springs

Fit them **in pairs**: both holes with the same number (picture). The ring's magnets pull a little on each spring; in a pair the pulls cancel, so turning stays smooth. Spread the pairs round, e.g. pairs 1, 2, 5 and 8 to start.

![Spring pairs](img/spring-pairs.png)

Model estimate (a 45 g MX spring assumed, about 0.43 N each at the installed 10.3 mm):

| Springs | Screen centre | Dimple | Ring edge |
|---|---|---|---|
| 4 | only just holds the weight | | |
| 6 | 1.7 N | 1.0 N | 0.9 N |
| **8 (start)** | **2.6 N** | **1.4 N** | **1.3 N** |
| 12 | 4.3 N | 2.4 N | 2.1 N |
| 16 | 6.0 N | 3.3 N | 3.0 N |

Test print 3 was 4.3 N at the centre. If your springs are short (12-13 mm free) each pushes about half as hard, so you need more. If even 16 is too few or too many, give me the free length and the outside diameter of one: the cup depth and width are one number each.

## Click (no stop pins any more)

With the ring untouched: grub screw in until the switch clicks, then **out ½ turn**. No click at rest, click after about 0.25 mm. The plate now goes down until the switch's plunger bottoms out (0.65 mm). The switch sits 0.5 mm lower than before, so its body never reaches the plate's pocket even if the plate turns a little (nothing indexes it now).

## Bezel pads, seen from the back with the header at 12 o'clock

- 12 o'clock: past the header, on bare board.
- Just above 3 o'clock: beside the small red part (the red part is further in).
- Half past 7: on the little round hole left of the BAT socket.

Before printing, hold the board and check those three spots are bare out to the edge. The USB-C goes in the relief at 9 o'clock. Expected: the board drops in and sits flat on the 3 pads, the glass flush, and it can't fall through. A few dots of hot glue at the edge hold it down (as before).
