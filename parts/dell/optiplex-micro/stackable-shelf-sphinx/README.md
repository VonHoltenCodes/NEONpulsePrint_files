# Stackable shelf for Dell OptiPlex 3080 and 3090 Micro, sphinx edition

A desktop shelf that holds one Dell OptiPlex 3080 or 3090 Micro (182 x 178.56 x 36 mm), with NEON PULSE Print sphinx faces as open side panels. Print one per PC and stack them: pegs on the four posts drop into sockets under the next shelf.

## Status

Printed in PLA and test-fitted, with and without the [glow ears and eyes](../stackable-shelf-sphinx-glow/). The fit between stacked shelves has been checked in CAD.

## What is here

- `source/stack_shelf_sphinx.stl` and `.step`: the shelf, 8.2 x 7.3 x 2.25 in. Every shelf is the same part.
- `source/stack_shelf_sphinx.py`: the CadQuery script that adds the sphinx sides. It starts from a plain version of the shelf that is not published yet, so to make changes, start from the `.step` file.
- `sliced/`: ready for a Bambu Lab X2D with a 0.4 mm nozzle, in PLA and PETG

## Fitting

- Each shelf adds 50 mm (about 2 in) of height and leaves about 10 mm of air above the PC.
- The PC slides in from the front. The front and back are open, the floor is slotted, and air passes through the ears, eyes and gaps in the sides.
- Pegs have 0.3 mm clearance on each side.
- Recesses under the floor take 12 mm stick-on rubber feet for the bottom shelf.
- Optional: [glow-in-the-dark ears and eyes](../stackable-shelf-sphinx-glow/) plug in from the inside, with no change to the shelf.

## Printing

- No supports. 0.2 mm layers, 3 walls, 15% infill, 3 mm brim.
- The rail along the top of each side prints as a short bridge between the ears, about 1 in at most.
- PLA: about 4 h 4 min and 148 g. PETG: about 4 h 25 min and 143 g. PETG holds up better to heat.

## License

CC BY 4.0, sphinx included. Credit NEONpulsePrint. See `LICENSE.txt`.
