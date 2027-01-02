# First circuit in five commands

In the folder containing SKILL.md run these examples using Python 3.9+. No EDA session is needed. Use python3 or py -3 as appropriate.

~~~sh
python -B scripts/draft.py examples/schematic.json
python -B scripts/draft.py examples/place.json
python -B scripts/draft.py examples/route.json
python -B scripts/draft.py examples/bga.json
python -B scripts/draft.py examples/pair.json
~~~

Run python -B scripts/test_draft.py for the regression suite. Each example reads a JSON file and prints a candidate or exits with code 2. Use an integer grid with origin at the top left, rightward X and downward Y. Maximum area is 250000 cells. Record the pitch and map coordinates back to the editor explicitly. Each blocks entry is an inclusive [left,top,right,bottom] rectangle. Round obstacles outwards including board edges, tolerances, trace radius and clearance. Empty blocks assume a verified empty region.

1. Schematic generation and arrangement. Follow J1.1 → R1.1, R1.2 → D1.A and D1.K → J1.2. Expect six terminals and three wires. Each part has an envelope size, fixed at or preferred near position and pins as local [x,y,net]. Move D1 near [28,9] in a copy, rerun and inspect preflight. A lone GND2 must fail. Confirm real pin mapping and polarity separately. With 3.3 V, typical 2 V LED drop and 2 mA, start at 650 ohms then check a 680 ohm part at worst case.
2. Placement uses fixed or nearest available upper-left positions in input order. Include courtyard in size and empty cells in gap. Check actual power pin proximity. Rotation and global optimization are outside this model.
3. Routing connects single-layer terminals with orthogonal A* paths or shortest paths into an existing tree. Set gap to minimum center spacing in cells including trace width. Inspect the SCL detour. Try changing the order if blocked. Recheck after chamfering corners.
4. BGA fanout starts at the top left ball center with even pitch. Each ball escapes diagonally outward by half a pitch on both axes. A null entry reserves the pad. Round pad, via and trace radii up with margin. Verify annular rings, solder mask, return planes and the next layer separately.
5. Pair uses vertically separated lines in a predominantly horizontal corridor with staggered 45 degree bends. Start and end specify the upper line. Pitch is center spacing and radius includes margin. Equal grid lengths say nothing about impedance, actual launches, via delay or reference continuity.

These are local geometry drafts. Never import the output as native EDA data. Back up first, map one approved group, read it back and check pin nets, assembly, cost, poured copper, native DRC and unrouted nets. Review real geometry including diagonals independently. See [case notes](cases.md).
