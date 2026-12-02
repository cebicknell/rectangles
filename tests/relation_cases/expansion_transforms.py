"""Rotate, mirror and swap test cases to generate all 169 configurations."""

from dataclasses import replace

from rectangles import Point, Rectangle, Segment, Containment, Adjacency, SubLineAdjacency
from relation_cases.relation_base_cases import Case

V = Segment.Orientation.VERTICAL
H = Segment.Orientation.HORIZONTAL


# --- Rotation: 90 degrees counterclockwise around the origin, (x, y) -> (-y, x)

def rotate_point(p: Point) -> Point:
    return Point(-p.y, p.x)


def rotate_rectangle(r: Rectangle) -> Rectangle:
    return Rectangle(-r.y_max, r.x_min, -r.y_min, r.x_max)


def rotate_side(s: Segment) -> Segment:
    if s.orientation == V:
        # A vertical side at x = f becomes a horizontal side at y = f.
        # Its y-range lo..hi becomes the x-range -hi..-lo.
        return Segment(H, low_endpoint=-s.high_endpoint, high_endpoint=-s.low_endpoint,
                       fixed_coordinate=s.fixed_coordinate)
    # A horizontal side at y = f becomes a vertical side at x = -f.
    # Its x-range lo..hi becomes the y-range lo..hi.
    return Segment(V, low_endpoint=s.low_endpoint, high_endpoint=s.high_endpoint,
                   fixed_coordinate=-s.fixed_coordinate)


def rotate_case(c: Case) -> Case:
    return replace(
        c,
        a=rotate_rectangle(c.a),
        b=rotate_rectangle(c.b),
        intersection=frozenset(rotate_point(p) for p in c.intersection),
        adjacency=frozenset(replace(s, overlap=rotate_side(s.overlap))
                            for s in c.adjacency),
        # Rotating doesn't change containment or adjacency types.
    )


# --- Mirror: flip left-to-right across the y-axis, (x, y) -> (-x, y)

def mirror_point(p: Point) -> Point:
    return Point(-p.x, p.y)


def mirror_rectangle(r: Rectangle) -> Rectangle:
    return Rectangle(-r.x_max, r.y_min, -r.x_min, r.y_max)


def mirror_side(s: Segment) -> Segment:
    if s.orientation == V:
        # A vertical side at x = f moves to x = -f; its y-range is unchanged.
        return replace(s, fixed_coordinate=-s.fixed_coordinate)
    # A horizontal side keeps its y; its x-range lo..hi becomes -hi..-lo.
    return replace(s, low_endpoint=-s.high_endpoint, high_endpoint=-s.low_endpoint)


def mirror_case(c: Case) -> Case:
    return replace(
        c,
        a=mirror_rectangle(c.a),
        b=mirror_rectangle(c.b),
        intersection=frozenset(mirror_point(p) for p in c.intersection),
        adjacency=frozenset(replace(s, overlap=mirror_side(s.overlap))
                            for s in c.adjacency),
    )


# --- Swap: exchange which rectangle is a and which is b

SWAPPED_CONTAINMENT = {
    Containment.A_CONTAINS_B: Containment.B_CONTAINS_A,
    Containment.B_CONTAINS_A: Containment.A_CONTAINS_B,
    Containment.EQUAL: Containment.EQUAL,
}


def swap_containment(containment: Containment | None) -> Containment | None:
    if containment is None:
        return None
    return SWAPPED_CONTAINMENT[containment]


SWAPPED_COVERS = {SubLineAdjacency.Covers.A_COVERS_B: SubLineAdjacency.Covers.B_COVERS_A,
                  SubLineAdjacency.Covers.B_COVERS_A: SubLineAdjacency.Covers.A_COVERS_B}


def swap_adjacency(adjacency: Adjacency) -> Adjacency:
    if isinstance(adjacency, SubLineAdjacency):
        return SubLineAdjacency(adjacency.overlap, SWAPPED_COVERS[adjacency.covers])
    return adjacency


def swap_case(c: Case) -> Case:
    # The shapes don't move, so points and sides stay the same. Only the
    # labels that refer to a or b change.
    return replace(
        c,
        a=c.b,
        b=c.a,
        containment=swap_containment(c.containment),
        adjacency=frozenset(
            swap_adjacency(s) for s in c.adjacency),
    )


# --- Expansion

def expand_case(case: Case) -> list[Case]:
    """Every rotation, mirror image and swap of a case (16 versions).

    Symmetric cases repeat some configurations at different coordinates.
    Those repeats are kept; they're still correct cases.
    """
    results: list[Case] = list()
    for swapped in (False, True):
        for mirrored in (False, True):
            current = swap_case(case) if swapped else case
            current = mirror_case(current) if mirrored else current
            for quarter_turns in range(4):
                name = f"{case.name}-rot{quarter_turns * 90}"
                if mirrored:
                    name += "-mirror"
                if swapped:
                    name += "-swap"
                results.append(replace(current, name=name))
                current = rotate_case(current)
    return results


def expand(cases: list[Case]) -> list[Case]:
    return [expanded for case in cases for expanded in expand_case(case)]
