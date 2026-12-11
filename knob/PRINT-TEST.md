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
| `knob-bezel*.stl` | **Four bezels to try** (A ring, B standoffs, C cone, D 3 pads): see *Bezel* below. Each has 3 slots in its bottom for the post's tabs. |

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

## Bezel: four to try (they print in minutes)

![Where each bezel touches the board](img/bezel-options.png)

Your two new photos were matched to the model through the 3 standoffs (to about 0.3 mm), and every part near the board's back edge was measured: BOOT, PWR, both mics, the red chip, BAT, SPK, the header's ends. Each bezel below keeps clear of all of them (the model's clash check says 0 for every one). Green in the picture = where it touches your board.

| File | How it holds the board |
|---|---|
| `knob-bezel-A-ring.stl` | **A: ring.** One ledge right round the edge, 1.0 mm under it, broken only where a part sits. The board can sit 0.5 mm off-centre and still rest everywhere. |
| `knob-bezel-B-standoffs.stl` | **B: standoffs.** The two standoffs by the header drop into holes (3.8 for the 3.5 standoffs), plus a ledge piece either side of the third. Goes in only one way round, can't slide. |
| `knob-bezel-C-cone.stl` | **C: cone** (your idea). The wall narrows at 45° to 46.08 right where the board's bottom edge is: the board centres itself and sits on its own edge all round. |
| `knob-bezel.stl` | **D: 3 pads**, today's earlier version, for comparison. |

All four keep the glass seat as it is (it fits) and the USB-C relief.

**Bezel on the post (12-11):** the post's 3 tabs fit 3 slots in the bezel's bottom, 0.15 mm play a side. They are spaced unevenly, so the bezel only drops on one way round: centred, with its USB-C relief over the post's USB notch. Turn it until it drops, try it dry, then epoxy. The cardboard strips aren't needed any more. On the old press plate (no tabs) the new bezels still sit flat; they just don't lock.

**Putting the screen in:** turn it until the USB-C is over the dark recess you can see at the bottom of the wall, then let it drop. If it stays up, it's turned wrong: turn it, don't push.

**What to tell me per bezel:** does it drop in by itself, does the glass sit flush (0.2 below the rim) all round, does it rock when you press an edge, and can you get it out again (it has to come out for flashing).

**If B won't go in:** the standoffs are bigger than 3.5: give me their diameter. **If B or C rocks or holds one side up while A doesn't:** the board isn't centred under the glass on your module, which A ignores and B and C don't. Then I offset them.

Screws in the standoffs would hold best, but the screws would sit under the board inside the post, where you can't reach them once the bezel is glued.
