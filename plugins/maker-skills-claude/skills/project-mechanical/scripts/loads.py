"""Shelf sag, tipping and wood movement, in mm, N and kg.
  python loads.py sag MATERIAL SPAN DEPTH THICKNESS LOAD_PER_MM [POINT_N [EDGE_HEIGHT EDGE_THICKNESS]]   load in N/mm: light books 0.29, heavy books 0.58, tins 0.88; EDGE is a strip of the same material on edge under the front
  python loads.py tip KG CENTER_FROM_FRONT_FEET TOTAL_HEIGHT                empty weight; with drawers open, use the center of mass as it is then
  python loads.py move SPECIES WIDTH [MOISTURE_POINTS]                      4 points indoors, 8 or more outdoors"""
import sys

# Stiffness in N/mm2, at the cautious end. Sources: Wood Handbook ch. 12 for panels, HMR and Oklahoma State for species. Acrylic, aluminium and steel are the usual rounded figures.
E = {"plywood": 6960, "mdf": 3585, "particleboard": 2760, "osb": 4400, "spf": 8270, "white pine": 8550, "douglas fir": 13400, "poplar": 10900,
     "red oak": 12500, "maple": 12600, "walnut": 11600, "acrylic": 3100, "aluminium": 69000, "steel": 200000}
MOVE = {"red oak": .00369, "white oak": .00365, "maple": .00353, "poplar": .00289, "walnut": .00274, "ash": .00274, "douglas fir": .00267, "southern pine": .00263, "cherry": .00248, "white pine": .00212}

def sag(material, span, depth, thick, load, point=0, edge_h=0, edge_t=0):
    """Always as if the ends only rest on something. Real fixed shelves sagged 2.5 to 3.5 times what the 'fixed' formula says."""
    ei = E[material] * (depth * thick ** 3 + edge_t * edge_h ** 3) / 12  # the strip counted beside the shelf, not as one glued beam: on the safe side
    return 5 * load * span ** 4 / (384 * ei) + point * span ** 3 / (48 * ei)

def longest(material, depth, thick, load): return (384 * E[material] * depth * thick ** 3 / 12 / (600 * 5 * load)) ** (1 / 3)
def tips_at(kg, center, height): return kg * 9.81 * center / height
def move(species, width, points=4): return width * points * MOVE[species]

def main(a):
    known = {"sag": E, "move": MOVE}.get(a[0])
    if known and a[1].lower() not in known: sys.exit(f"{a[1]} is not in the table. Use one of: {', '.join(known)}")
    if a[0] == "sag":
        m, n = a[1].lower(), [float(x) for x in a[2:]]; now, limit = sag(m, *n), n[0] / 600
        print(f"{m}: sags {now:.1f} mm at first, about {now * 1.5:.1f} mm after some months. Limit {limit:.1f} mm (span/600).")
        if now <= limit: print("OK for looks. This doesn't check that the fixings hold.")
        else: sys.exit("TOO MUCH SAG. " + (f"This thickness takes {longest(m, *n[1:4]):.0f} mm under this load. " if len(n) == 4 else "") + "Add a support in the middle first, then a stiff front edge, then thickness.")
    elif a[0] == "tip":
        kg, center, height = map(float, a[1:4]); hand = min(height, 1422)  # 56 in, the highest that the US test pulls
        f = tips_at(kg, center, hand); child = 27 * 150 > kg * center
        print(f"Tips over with a pull of {f:.0f} N ({f / 4.448:.1f} lb) at {hand:g} mm. The US test for clothing storage is 44.5 N (10 lb). " + ("Below it: TIPS TOO EASILY." if f < 44.5 else "Above it."))
        print("A 27 kg child who hangs on the front, with their weight about 150 mm in front of the feet (assumed), " + ("TIPS IT OVER." if child else "doesn't tip it in this estimate. Jumping or open drawers still can."))
        if height >= 686: print("ANCHOR IT to a stud whatever the numbers say: it is 686 mm (27 in) or taller.")
        elif f < 44.5 or child: print("Make it wider or heavier at the bottom, or anchor it.")
    elif a[0] == "move": print(f"{a[1]} moves about {move(a[1].lower(), *map(float, a[2:])):.1f} mm across that width, if flat-sawn. Quarter-sawn: about half. Nothing may hold the whole width rigidly.")
    else: sys.exit(__doc__)

if __name__ == "__main__": main(sys.argv[1:]) if len(sys.argv) > 3 else sys.exit(__doc__)
