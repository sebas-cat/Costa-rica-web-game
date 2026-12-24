"""Shop rows of the Paseo de los Estudiantes: python scripts/blender/paseo.py

Each row is one landmark covering several mapped buildings. paseo_1.py to paseo_4.py hold the fronts, one stretch each.
"""
import math

from barrios import CITY, FOOT, Site, box, prism, reset, wall_frame


class Lot(Site):
    """One building of a row. Its frame `f(u, v, o)` is the street front: u right, v up from the pavement, o outward.

    w: width of the front. d: depth. All heights passed to the methods count from the pavement at this front.
    """

    def __init__(self, site, outline):
        self.__dict__.update(site.__dict__)
        self.rings = [[site.loc(x / 10, y / 10) for x, y in zip(r[::2], r[1::2])] for r in outline]
        ring = self.rings[0]
        sides = [(a, b) for a, b in zip(ring, ring[1:] + ring[:1])]
        # Street walls face -y in the model's frame; the outline runs counter-clockwise, so they go left to right.
        street = [(a, b) for a, b in sides if b[0] - a[0] > 0.8 * math.dist(a, b) and math.dist(a, b) > 1.5]
        near = min(min(a[1], b[1]) for a, b in street)
        self.front = max((s for s in street if min(s[0][1], s[1][1]) < near + 2.5), key=lambda s: math.dist(*s))
        (ax, ay), (bx, by) = self.front
        self.w = math.dist(*self.front)
        self.turn = math.degrees(math.atan2(by - ay, bx - ax))
        self.x, self.y = (ax + bx) / 2, (ay + by) / 2
        self.z = site.rise(self.x, self.y)
        self.d = max(y for _, y in ring) - self.y
        self.f = self.frame(self.x, self.y, self.turn)

    def frame(self, x, y, turn):
        """wall_frame with v counted from this lot's pavement."""
        f = wall_frame(x, y, turn)
        return lambda u, v, o: f(u, v + self.z, o)

    def block(self, top, mat, base=-FOOT):
        return super().block(top + self.z, mat, base + self.z)

    def walls(self, shortest=5.0, ring=None):
        for _, n, (x, y) in super().walls(shortest, ring):
            r = self.rings[0]
            a, b = next((a, b) for a, b in zip(r, r[1:] + r[:1]) if math.dist(((a[0] + b[0]) / 2, (a[1] + b[1]) / 2), (x, y)) < 1e-6)
            yield self.frame(x, y, math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))), n, (x, y)

    def gable(self, top, rise, mat, over=0.4):
        """Pitched sheet roof with its ridge parallel to the street, over the lot's width and depth."""
        f, d, n = self.f, self.d, self.w + over * 2
        prism([(over, top), (over, top + 0.14), (-d / 2, top + rise), (-d - over, top + 0.14), (-d - over, top)], n, mat, lambda a, b, o: f(o - n / 2, b, a))


def lots(key):
    """Clears the scene and returns the row's buildings in the order of landmarks.json."""
    reset()
    site = Site(key)
    return [Lot(site, outline) for outline in CITY[key]]


if __name__ == "__main__":
    import paseo_1
    import paseo_2
    import paseo_3
    import paseo_4

    for part in (paseo_1, paseo_2, paseo_3, paseo_4):
        part.build()
