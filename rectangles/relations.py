from typing import Literal, TypeAlias
from dataclasses import dataclass
from enum import Enum
from .rectangle import Rectangle, Point, Segment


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


class AdjacencyKind(Enum):
    PROPER = "proper"
    SUB_LINE = "sub_line"
    PARTIAL = "partial"


AorB: TypeAlias = Literal["a", "b"]


@dataclass(frozen=True)
class SharedSide:
    overlap: Segment
    kind: AdjacencyKind
    # Sub-line only: "a" or "b", whichever rectangle's side lies entirely
    # within the other's side. None for proper and partial.
    covered: AorB | None = None

    def __post_init__(self):
        if self.kind == AdjacencyKind.SUB_LINE:
            if self.covered is None:
                raise ValueError(
                    "Sub-line adjacency must have a non-None covered field")
        else:
            if self.covered is not None:
                raise ValueError(
                    "Non Sub-line adjacency must have a None covered field")
