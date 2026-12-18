r"""Stars for scripts/threejs/nightsky.js: the Yale Bright Star Catalogue, 5th revised ed. (Hoffleit & Warren 1991; the file bsc5.dat.gz of the
SAO Telescope Data Center, tdc-www.harvard.edu/catalogs/bsc5.html - download it only with the user's consent, into its own folder).
Fixed-width records: RA / Dec J2000 in bytes 76-90, V magnitude 103-107, B-V 110-114.
    python -I make_stars.py <bsc5.dat.gz> <out: public/stars.bin>
Out: float32 per star: x, y, z (unit vector, equatorial J2000: x to RA 0h, z to the north pole), V mag, B-V (0.6 where the catalogue has
none), brightest first, about 9,100 stars / 180 KB.  Precession to today (about 0.4 deg) is left out: it does not show at this scale."""
import gzip, math, os, struct, sys
src, out = sys.argv[1], sys.argv[2]
rows = []; skipped = 0
with gzip.open(src, "rt", encoding="latin-1") as f:
    for line in f:
        line = line.rstrip("\n").ljust(197)
        try:
            rah, ram, ras = int(line[75:77]), int(line[77:79]), float(line[79:83])
            sgn = -1.0 if line[83] == "-" else 1.0
            ded, dem, des = int(line[84:86]), int(line[86:88]), int(line[88:90])
            vmag = float(line[102:107])
        except ValueError:
            skipped += 1; continue                                  # novae / removed objects have no position or magnitude
        bv_s = line[109:114].strip(); bv = float(bv_s) if bv_s else 0.6
        ra = math.radians(15.0 * (rah + ram / 60.0 + ras / 3600.0)); dec = math.radians(sgn * (ded + dem / 60.0 + des / 3600.0))
        rows.append((math.cos(dec) * math.cos(ra), math.cos(dec) * math.sin(ra), math.sin(dec), vmag, bv))
rows.sort(key=lambda r: r[3])                                       # brightest first (a magnitude cut is then a prefix)
with open(out, "wb") as f:
    for r in rows: f.write(struct.pack("<5f", *r))
mags = [r[3] for r in rows]
print("stars %d (skipped %d), V %.2f .. %.2f, %.0f KB -> %s" % (len(rows), skipped, min(mags), max(mags), os.path.getsize(out) / 1024, out))
for name, (x, y, z, m, b) in [("brightest", rows[0])]:
    print(name, "RA %.2f h Dec %.2f deg V %.2f B-V %.2f" % ((math.degrees(math.atan2(y, x)) % 360) / 15, math.degrees(math.asin(z)), m, b))
