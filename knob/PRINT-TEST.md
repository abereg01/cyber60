# Knob: test print 4 (2026-12-10)

Print these, one each, from `print/`. Do not scale them or add shrink/hole compensation (the files already have it).

| File | What changed |
|---|---|
| `knob-tray.stl` | The 4 spring pillars are gone (the springs now stand in the mid frame). Nothing else. |
| `knob-mid-frame.stl` | A ring of **16 cups for keyboard springs** (Ø4.15 printed for your 3.85 springs, 3 mm deep). The 4 big spring holes, their collars and the 2 stop pins are gone. The switch now sits **0.5 mm down in a 2 mm deep pocket**, 0.05 mm over its size (12.94 × 5.93): a push fit. |
| `knob-ring.stl` | **Print UPSIDE DOWN again** (the file lies that way): joint face on the bed, no supports. No poles; 3 key pockets (6.1 × 3.1, 2.5 deep) in the joint face. |
| `knob-ring-cap.stl` | 3 key pockets (1.5 deep) instead of the pole holes. Print as before: joint face on the bed, dimple up. |
| `knob-ring-keys.stl` | **New**: 4 keys 6 × 3 × 3.4 (3 + a spare). Flat. A key is 0.6 shorter than its two pockets together, so a sagged pocket ceiling can't hold the cap off. |
| `knob-press-plate.stl` | **Reprint (12-11):** 3 small tabs on top of the post (4 wide, 1.2 high) that the bezel drops onto. Nothing else changed. |
| `knob-bezel.stl` | **Bezel A** (your pick) with the ledge wider at your 4 marks, and 3 slots in its bottom for the post's tabs: see *Bezel* below. |

Not changed, do not reprint: `knob-top-ring.stl`, `dock.stl`, `dock-lid.stl`. `knob-spring-shims.stl` is gone (the spring count is the tuning now).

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

## Bezel: A, with 4 wider spots (12-11)

`knob-bezel.stl` is now bezel A, your pick: one ledge right round, 1.0 mm under the board's edge, broken only where a part sits. Where you drew in orange, the ledge now reaches further under the board, as far as the parts allow (seen from the back, header at 12 o'clock):

| Where | Ledge reaches in to | Limited by |
|---|---|---|
| 12 o'clock, above the header | 1.8 mm from the board's edge (was 1.0) | the header's socket, about 1.6 mm further in |
| Between BOOT and the red part (about 2 o'clock) | 3.0 mm | the antenna socket further in, BOOT and the red part either side |
| Below the USB-C, above MIC1 | 2.2 mm | the USB-C relief, MIC1, the small parts further in |
| Over the little round hole between MIC1 and BAT | 2.2 mm | the small parts further in, MIC1, BAT |

The ledge presses on the round hole and on the DN/DP and SDA/SCL pads: all flat, nothing soldered there.

Your photo also suggests the board sits about 1 mm off-centre in the glass, shifted towards the BAT/MIC1 side, which A ignores. That's why there's a gap between the ledge and the board at the top and on the right.

**Bezel on the post:** the post's 3 tabs fit 3 slots in the bezel's bottom, 0.15 mm play a side. They are spaced unevenly, so the bezel only drops on one way round: centred, with its USB-C relief over the post's USB notch. Turn it until it drops, try it dry, then epoxy. On the old press plate (no tabs) it still sits flat; it just doesn't lock.

**Putting the screen in:** turn it until the USB-C is over the dark recess you can see at the bottom of the wall, then let it drop. If it stays up, it's turned wrong: turn it, don't push. **If the board won't sit flat at one of the 4 wider spots,** a part is there after all: shave that spot back with a knife and tell me which one.
