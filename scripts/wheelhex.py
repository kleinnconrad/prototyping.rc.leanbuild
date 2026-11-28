"""Wheel hex (aluminium 7075, turned and milled - or metal print): the 17 mm hex between axle and wheel.

Conrad's wheels (HRC60806B37) have their hub seat close to their outer face. On the ARRMA hexes they would sit
12 mm further in. This hex has that much more offset, so the tyres stay at the track width of the car; the same
part on all four axles (the ARRMA front and rear hexes differ by a collar).

- 17 mm across the flats over its whole length, from the outer wheel bearing to the hub seat of the wheel,
- an 8 mm bore for the stub of the ARRMA axle and a slot across its inboard face for the ARRMA hex pin
  (2.5 x 16.8): the pin drives it, as in the ARRMA hex,
- an M5 thread through the rest of its length: a set screw from the outer end presses on the end of the stub and
  holds the hex on the pin (ARRMA does the same with a 5 x 5 set screw),
- an M12 x 1 nose for the ARRMA wheel nut (thread to be checked on the nut). Threads are not modelled.

Part coordinates: x along the axle, x = 0 = inboard face (against the bearing), +x toward the wheel nut.
"""
from cqkit import *
import params as P


def wheel_hex():
    ln, pin, bore = P.WHEEL_HEX
    s = wp(cq.Workplane("YZ").polygon(6, P.HEX_AF / math.cos(math.pi / 6)).extrude(ln).val()).edges().chamfer(0.4)
    s = s.union(cyl("x", (0, 0), P.HEX_THREAD_D / 2, ln - 0.5, ln + P.HEX_NOSE).faces(">X").edges().chamfer(0.6))
    cuts = [chole("x", (0, 0), 4.0, 0, bore, cb=0),                            # the stub of the axle
            cyl("x", (0, 0), 2.1, bore - 0.5, ln + P.HEX_NOSE + 1),            # core hole for the M5 set screw
            box(-1, pin + 1.3, -1.3, 1.3, -10, 10),                            # slot for the hex pin, open inboard
            cyl("z", (pin, 0), 1.3, -10, 10)]
    return s.cut(union(*cuts))
