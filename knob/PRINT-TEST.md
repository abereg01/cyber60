# Knob: test print 4 (2026-12-10)

Print these, one each, from `print/`. Do not scale them or add shrink/hole compensation (the files already have it).

| File | What changed |
|---|---|
| `knob-tray.stl` | The 4 spring pillars are gone (the springs now stand in the mid frame). Nothing else. |
| `knob-mid-frame.stl` | A ring of **16 cups for keyboard springs** (Ø4.15 printed for your 3.85 springs, 3 mm deep). The 4 big spring holes, their collars and the 2 stop pins are gone. The switch now sits **0.5 mm down in a 2 mm deep pocket**, 0.05 mm over its size (12.94 × 5.93): a push fit. |
| `knob-ring.stl` | **Print UPSIDE DOWN again** (the file lies that way): joint face on the bed, no supports. No poles; 3 key pockets (6.1 × 3.1, 2.5 deep) in the joint face. |
| `knob-ring-cap.stl` | 3 key pockets (1.5 deep) instead of the pole holes. Print as before: joint face on the bed, dimple up. |
| `knob-ring-keys.stl` | **New**: 4 keys 6 × 3 × 3.4 (3 + a spare). Flat. A key is 0.6 shorter than its two pockets together, so a sagged pocket ceiling can't hold the cap off. |
| `knob-bezel.stl` | **3 narrow pads** (3.5 wide, reaching 1.8 under the board's edge; were 4 × 8 wide reaching 0.6) placed where the board's back edge is bare, and a **relief for the USB-C** in the wall. Glued to the post as before, with the relief over the post's USB notch. |

Not changed, do not reprint: `knob-press-plate.stl` (its 4 old spring cups and 2 pin holes stay unused; 2 spring pairs stand right under the old cups), `knob-top-ring.stl`, `dock.stl`, `dock-lid.stl`. `knob-spring-shims.stl` is gone (the spring count is the tuning now).

## Springs

Fit them **in pairs**: both holes with the same number (picture). The ring's magnets pull a little on each spring; in a pair the pulls cancel, so turning stays smooth. Spread the pairs round, e.g. pairs 1, 2, 5 and 8 to start.

![Spring pairs](img/spring-pairs.png)

Your springs: 14.4 mm long, 3.85 wide. In the knob each stands at 10.3 mm and pushes about half its rated
weight (estimate). Force to click at the screen centre:

| Springs | 45 g | 62 g | 80 g |
|---|---|---|---|
| 6 | too few | 1.0 N | 1.6 N |
| **8 (start)** | 1.0 N | **1.6 N** | 2.4 N |
| 12 | 1.9 N | 2.9 N | 4.0 N |
| 16 | 2.8 N | 4.1 N | 5.6 N |

The fewest springs that hold the plate up: 7 (45 g), 5 (62 g), 4 (80 g). Test print 3 was 4.3 N. At the dimple it
takes about 55 % of the centre force, at the ring edge 50 %. **Both springs of a pair must be the same weight**
(the cancelling needs two equal springs); you can mix weights between pairs to fine-tune.

## Click (no stop pins any more)

With the ring untouched: grub screw in until the switch clicks, then **out ½ turn**. No click at rest, click after about 0.25 mm. The plate now goes down until the switch's plunger bottoms out (0.65 mm). The switch sits 0.5 mm lower than before, so its body never reaches the plate's pocket even if the plate turns a little (nothing indexes it now).

## Bezel pads, seen from the back with the header at 12 o'clock

- 12 o'clock: past the header, on bare board.
- Just above 3 o'clock: beside the small red part (the red part is further in).
- Half past 7: on the little round hole left of the BAT socket.

Before printing, hold the board and check those three spots are bare out to the edge. The USB-C goes in the relief at 9 o'clock. Expected: the board drops in and sits flat on the 3 pads, the glass flush, and it can't fall through. A few dots of hot glue at the edge hold it down (as before).
