# Stackable six-bay SSD shelf

Holds six 2.5-inch SSDs and stacks with our [OptiPlex Micro sphinx shelves](../stackable-shelf-sphinx/). Two parts: a base and a screw-down lid.

## Status

The base is printed in PLA and test-fitted: it stacks with the OptiPlex Micro shelves, and the [rocket caddies](../stackable-ssd-nas-caddy/) slide in. The fit with real drives and the lid have not been tested in print yet. Print the slot test and try your drives before the long print.

## What is here

- `source/ssd_nas_base`: 8.2 x 7.3 x 2.25 in, two columns of three drives, room behind them for cables and adapters, and a mount for a 40 mm fan
- `source/ssd_nas_lid`: vented sphinx lid, sits flush under the next shelf
- `source/ssd_slot_test.stl`: a 12 mm slice of one column, to check your drives
- `source/ssd_nas.py`: the CadQuery script that makes them
- `sliced/`: ready for a Bambu Lab X2D with a 0.4 mm nozzle, in PLA and PETG

This is the shelf only. It has no electronics: you bring the drives, cables and adapters.

## Fitting

- Made for 7 mm and 9.5 mm drives. Slide them in from the front; small bumps hold them in place. Lift the front slightly to pull one out.
- With the rocket caddies, 7 mm drives only.
- Space behind the drives is about 75 mm deep. Two cable openings at the back are closed by the lid, so plugs go in without threading.
- Lid: four M3 x 10 flat-head screws. You can leave it off when another shelf sits on top.
- Fan: 40 mm square, 32 mm hole spacing.
- The [glow face](../stackable-ssd-nas-glow/) pushes in behind the front sphinx.

## Printing

- No supports. The lid prints top face down.
- PETG is suggested because of drive heat.
- Base: about 5 h 51 min and 215 g in PETG, 5 h 16 min and 224 g in PLA.
- Lid: about 2 h 4 min and 66 g in PETG, 1 h 57 min and 69 g in PLA.

## License

CC BY 4.0, sphinx included. Credit NEONpulsePrint. See `LICENSE.txt`.
