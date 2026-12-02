from typing import TypeAlias
from dataclasses import dataclass
from enum import Enum, auto
from .geometry import Rectangle, Point, Segment


def corner_touch(ra: Rectangle, rb: Rectangle) -> Point | None:
    """Return the point that the corners of two rectangles touch, if they do, or None

    Safe to return early since it is comparing opposite corners of each rectangle, and a match
    in any of them disqualifies the rest.
    """
    if ra.bottom_left_corner == rb.top_right_corner:
        return ra.bottom_left_corner
    if ra.top_left_corner == rb.bottom_right_corner:
        return ra.top_left_corner
    if ra.top_right_corner == rb.bottom_left_corner:
        return ra.top_right_corner
    if ra.bottom_right_corner == rb.top_left_corner:
        return ra.bottom_right_corner
    return None


def side_intersection(vert: Segment, horiz: Segment) -> Point | None:
    """Given a vertical side and horizontal side, return the point of intersection if it exists, or else return None

    Uses a strict comparison because our definition of intersection excludes any point that is the end of a
    side (that isn't a corner touch).
    """

    if (horiz.low_endpoint < vert.fixed_coordinate < horiz.high_endpoint
            and vert.low_endpoint < horiz.fixed_coordinate < vert.high_endpoint):
        return Point(vert.fixed_coordinate, horiz.fixed_coordinate)
    return None


def intersection(ra: Rectangle, rb: Rectangle) -> set[Point]:
    """Return the intersection points, if any, of the two rectangles based on our definition of intersecting"""

    corner = corner_touch(ra, rb)
    if corner is not None:
        # Opposite corners touching (e.g. a's top-right is b's bottom-left) means the
        # rectangles lie diagonally apart, so they meet nowhere else.
        return {corner}

    intersect_points: set[Point] = set()
    for vert_sides, horiz_sides in ((ra.vertical_sides, rb.horizontal_sides),
                                    (rb.vertical_sides, ra.horizontal_sides)):
        for vert_side in vert_sides:
            for horiz_side in horiz_sides:
                intersect_point = side_intersection(vert_side, horiz_side)
                if intersect_point is not None:
                    intersect_points.add(intersect_point)

    return intersect_points


class Containment(Enum):
    A_CONTAINS_B = "a_contains_b"
    B_CONTAINS_A = "b_contains_a"
    EQUAL = "equal"  # each contains the other


def containment(ra: Rectangle, rb: Rectangle) -> Containment | None:
    """Return which rectangle contains the other, edges included, EQUAL if they are identical, or None"""

    if ra == rb:
        return Containment.EQUAL
    if ra.contains(rb):
        return Containment.A_CONTAINS_B
    if rb.contains(ra):
        return Containment.B_CONTAINS_A
    return None


@dataclass(frozen=True)
class ProperAdjacency:
    """Two sides lie exactly on top of each other. The overlap is equal to the sides."""

    overlap: Segment


@dataclass(frozen=True)
class SubLineAdjacency:
    """One rectangle's side in the adjacency is fully covered by the other's
    The overlap is the shorter of the two.
    """
    class Covers(Enum):
        A_COVERS_B = auto()  # b's side lies entirely within a's
        B_COVERS_A = auto()  # a's side lies entirely within b's

    overlap: Segment
    covers: Covers


@dataclass(frozen=True)
class PartialAdjacency:
    """The sides in the adjacency overlap, but each one extends past the other's end
    The overlap is the section they share.
    """
    overlap: Segment


Adjacency: TypeAlias = ProperAdjacency | SubLineAdjacency | PartialAdjacency


def side_adjacency(sa: Segment, sb: Segment) -> Adjacency | None:
    """Return where two sides overlap and the kind of adjacency that makes, or
    None if they don't overlap.

    The kind depends on how much of each side the overlap covers:
    - proper: all of both sides.
    - sub-line: all of one side, which is the one being covered.
    - partial: all of neither side.
    """

    side_overlap = sa.overlap(sb)
    if side_overlap is None:
        return None

    if side_overlap == sa and side_overlap == sb:
        return ProperAdjacency(side_overlap)
    if side_overlap == sa:
        return SubLineAdjacency(side_overlap, covers=SubLineAdjacency.Covers.B_COVERS_A)
    if side_overlap == sb:
        return SubLineAdjacency(side_overlap, covers=SubLineAdjacency.Covers.A_COVERS_B)
    return PartialAdjacency(side_overlap)


def adjacency(ra: Rectangle, rb: Rectangle) -> set[Adjacency]:
    """Return the set of adjacent sides the rectangles have, including the kind
    of adjacency for each. Empty if no adjacency.
    """
    adjacencies: set[Adjacency] = set()
    for a_sides, b_sides in ((ra.vertical_sides, rb.vertical_sides),
                             (ra.horizontal_sides, rb.horizontal_sides)):
        for a_side in a_sides:
            for b_side in b_sides:
                adj = side_adjacency(a_side, b_side)
                if adj is not None:
                    adjacencies.add(adj)

    return adjacencies
