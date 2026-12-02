"""The 24 base cases for rectangle relationships.

Based on an expansion of Allen's Interval Algebra to use with 2D rectangles,
we have a way to formalize all the general relationships between two rectangles.

Allen's Interval Algebra defines 13 possible relationships between two 1D segments:
(https://qsrlib.readthedocs.io/en/latest/rsts/handwritten/qsrs/allen.html)

This is extended to 2D rectangles by the combinations of possible x axis segments and y axis segments
between two rectangles, so 13 * 13 = 169 general relations are possible.
(https://qsrlib.readthedocs.io/en/latest/rsts/handwritten/qsrs/ra.html)

Many of the 169 are the same configuration in a different direction. Grouping
them by rotation, mirroring and swapping which rectangle is a or b leaves 24
distinct configurations, listed here. Applying those transformations to both
rectangles (and to the expected results) reproduces all 169.

Expected intersections and shared sides are sets, so their order doesn't
matter.

NOTE: This is ONLY used for test generation of the general cases. The algorithm implementations
to calculate the actual relationships between any axis-aligned rectangles is completely unreliant
on this math or generation. 
"""
from dataclasses import dataclass
from rectangles import Point, Rectangle, Segment, Containment, Adjacency, PartialAdjacency, SubLineAdjacency, ProperAdjacency


@dataclass(frozen=True)
class Case:
    """Test case of two input rectangles and the expected intersection,
    containment, and adjacency results based on their relative positions.
    """
    name: str
    a: Rectangle
    b: Rectangle
    intersection: frozenset[Point]
    containment: Containment | None
    adjacency: frozenset[Adjacency]


V = Segment.Orientation.VERTICAL
H = Segment.Orientation.HORIZONTAL

BASE_CASES = [
    # --- Disjoint: every one expects nothing.
    # (before, before) b is up and to the right of a, apart on both axes.
    Case(
        name="apart-diagonal",
        a=Rectangle(0, 0, 2, 2),
        b=Rectangle(4, 4, 6, 6),
        intersection=frozenset(),
        containment=None,
        adjacency=frozenset(),
    ),
    # (before, meets) b is to the right of a; b's bottom is level with a's top.
    Case(
        name="apart-corner-level",
        a=Rectangle(0, 0, 2, 2),
        b=Rectangle(4, 2, 6, 4),
        intersection=frozenset(),
        containment=None,
        adjacency=frozenset(),
    ),
    # (before, overlaps) b is to the right of a; their heights partly overlap.
    Case(
        name="apart-overlapping-rows",
        a=Rectangle(0, 0, 2, 3),
        b=Rectangle(4, 2, 6, 5),
        intersection=frozenset(),
        containment=None,
        adjacency=frozenset(),
    ),
    # (before, starts) b is to the right of a; bottoms aligned, b is taller.
    Case(
        name="apart-flush-bottom",
        a=Rectangle(0, 0, 2, 2),
        b=Rectangle(4, 0, 6, 4),
        intersection=frozenset(),
        containment=None,
        adjacency=frozenset(),
    ),
    # (before, during) b is to the right of a; a's height lies within b's.
    Case(
        name="apart-a-within-height",
        a=Rectangle(0, 1, 2, 2),
        b=Rectangle(4, 0, 6, 4),
        intersection=frozenset(),
        containment=None,
        adjacency=frozenset(),
    ),
    # (before, equals) b is to the right of a; same bottom and top.
    Case(
        name="apart-equal-height",
        a=Rectangle(0, 0, 2, 4),
        b=Rectangle(4, 0, 6, 4),
        intersection=frozenset(),
        containment=None,
        adjacency=frozenset(),
    ),
    # --- Touching from outside.
    # (meets, meets) a's top-right corner touches b's bottom-left corner.
    # Note: based on our README definitions about intersection and adjacency, corner touches
    # are considered intersection only.
    Case(
        name="corner-touch",
        a=Rectangle(0, 0, 2, 2),
        b=Rectangle(2, 2, 4, 4),
        intersection=frozenset({Point(2, 2)}),
        containment=None,
        adjacency=frozenset(),
    ),
    # (meets, overlaps) a's right side and b's left side overlap only partly.
    Case(
        name="partial",
        a=Rectangle(0, 0, 2, 3),
        b=Rectangle(2, 2, 4, 5),
        intersection=frozenset(),
        containment=None,
        adjacency=frozenset({
            PartialAdjacency(Segment(V, low_endpoint=2, high_endpoint=3,
                                     fixed_coordinate=2)),
        }),
    ),
    # (meets, starts) a's right side lies within b's left side, flush at the bottom.
    Case(
        name="sub-line-flush",
        a=Rectangle(0, 0, 2, 2),
        b=Rectangle(2, 0, 4, 4),
        intersection=frozenset(),
        containment=None,
        adjacency=frozenset({
            SubLineAdjacency(Segment(V, low_endpoint=0, high_endpoint=2,
                                     fixed_coordinate=2), covers=SubLineAdjacency.Covers.B_COVERS_A),
        }),
    ),
    # (meets, during) a's right side lies within b's left side, away from both ends.
    Case(
        name="sub-line-centered",
        a=Rectangle(0, 1, 2, 2),
        b=Rectangle(2, 0, 4, 4),
        intersection=frozenset(),
        containment=None,
        adjacency=frozenset({
            SubLineAdjacency(Segment(V, low_endpoint=1, high_endpoint=2,
                                     fixed_coordinate=2), covers=SubLineAdjacency.Covers.B_COVERS_A),
        }),
    ),
    # (meets, equals) a's right side and b's left side are identical.
    Case(
        name="proper",
        a=Rectangle(0, 0, 2, 4),
        b=Rectangle(2, 0, 4, 4),
        intersection=frozenset(),
        containment=None,
        adjacency=frozenset({
            ProperAdjacency(Segment(V, low_endpoint=0, high_endpoint=4,
                                    fixed_coordinate=2)),
        }),
    ),
    # --- Overlapping, neither contains the other.
    # (overlaps, overlaps) a's top-right corner overlaps b's bottom-left corner.
    Case(
        name="overlapping-corners",
        a=Rectangle(0, 0, 3, 3),
        b=Rectangle(2, 2, 5, 5),
        intersection=frozenset({Point(2, 3), Point(3, 2)}),
        containment=None,
        adjacency=frozenset(),
    ),
    # (overlaps, starts) Overlapping, sharing part of the bottom side; a's top crosses b's left.
    # Note: this case's intersection result is relevant to the rule in the README definition
    # surrounding intersection of shared sides. These rectangles make perpendicular contact
    # with each other at 3 points: (0,2), (3,0), and (2,2). However because (0,2) and (3,0)
    # sit on the overlap segment of the side-share (adjacency) of the two rectangles, they
    # are not counted in the intersection result.
    # Other cases that have possible intersection results that are excluded by this rule are:
    # 'proper', 'overlap-share-top-and-bottom', 'overlap-share-one-side', 'l-shape',
    # 'poke-through-flush'... or any other case of adjacency with no overlap, or adjacency with
    # containment
    Case(
        name="overlap-share-one-side",
        a=Rectangle(0, 0, 3, 2),
        b=Rectangle(2, 0, 5, 4),
        intersection=frozenset({Point(2, 2)}),
        containment=None,
        adjacency=frozenset({
            PartialAdjacency(Segment(H, low_endpoint=2, high_endpoint=3,
                                     fixed_coordinate=0)),
        }),
    ),
    # (overlaps, during) a pokes into b through b's left side.
    Case(
        name="poke-through",
        a=Rectangle(0, 1, 3, 2),
        b=Rectangle(2, 0, 5, 4),
        intersection=frozenset({Point(2, 1), Point(2, 2)}),
        containment=None,
        adjacency=frozenset(),
    ),
    # (overlaps, equals) Overlapping horizontally, sharing parts of the top and bottom sides.
    Case(
        name="overlap-share-top-and-bottom",
        a=Rectangle(0, 0, 3, 4),
        b=Rectangle(2, 0, 5, 4),
        intersection=frozenset(),
        containment=None,
        adjacency=frozenset({
            PartialAdjacency(Segment(H, low_endpoint=2, high_endpoint=3,
                                     fixed_coordinate=0)),
            PartialAdjacency(Segment(H, low_endpoint=2, high_endpoint=3,
                                     fixed_coordinate=4)),
        }),
    ),
    # (starts, started_by) Tall a and wide b share the bottom-left corner, forming an L.
    Case(
        name="l-shape",
        a=Rectangle(0, 0, 2, 4),
        b=Rectangle(0, 0, 4, 2),
        intersection=frozenset({Point(2, 2)}),
        containment=None,
        adjacency=frozenset({
            SubLineAdjacency(Segment(V, low_endpoint=0, high_endpoint=2,
                                     fixed_coordinate=0), covers=SubLineAdjacency.Covers.A_COVERS_B),
            SubLineAdjacency(Segment(H, low_endpoint=0, high_endpoint=2,
                                     fixed_coordinate=0), covers=SubLineAdjacency.Covers.B_COVERS_A),
        }),
    ),
    # (starts, contains) Wide b crosses tall a, flush with a's left side.
    Case(
        name="poke-through-flush",
        a=Rectangle(0, 0, 2, 4),
        b=Rectangle(0, 1, 4, 2),
        intersection=frozenset({Point(2, 1), Point(2, 2)}),
        containment=None,
        adjacency=frozenset({
            SubLineAdjacency(Segment(V, low_endpoint=1, high_endpoint=2,
                                     fixed_coordinate=0), covers=SubLineAdjacency.Covers.A_COVERS_B),
        }),
    ),
    # (during, contains) Tall a and wide b cross like a plus sign.
    Case(
        name="cross",
        a=Rectangle(1, 0, 2, 4),
        b=Rectangle(0, 1, 4, 2),
        intersection=frozenset(
            {Point(1, 1), Point(1, 2), Point(2, 1), Point(2, 2)}),
        containment=None,
        adjacency=frozenset(),
    ),
    # --- Containment: b contains a in every case.
    # (starts, starts) a sits in b's bottom-left corner.
    Case(
        name="inside-corner",
        a=Rectangle(0, 0, 2, 2),
        b=Rectangle(0, 0, 4, 4),
        intersection=frozenset(),
        containment=Containment.B_CONTAINS_A,
        adjacency=frozenset({
            SubLineAdjacency(Segment(V, low_endpoint=0, high_endpoint=2,
                                     fixed_coordinate=0), covers=SubLineAdjacency.Covers.B_COVERS_A),
            SubLineAdjacency(Segment(H, low_endpoint=0, high_endpoint=2,
                                     fixed_coordinate=0), covers=SubLineAdjacency.Covers.B_COVERS_A),
        }),
    ),
    # (starts, during) a touches b's left side only.
    Case(
        name="inside-one-side",
        a=Rectangle(0, 1, 2, 2),
        b=Rectangle(0, 0, 4, 4),
        intersection=frozenset(),
        containment=Containment.B_CONTAINS_A,
        adjacency=frozenset({
            SubLineAdjacency(Segment(V, low_endpoint=1, high_endpoint=2,
                                     fixed_coordinate=0), covers=SubLineAdjacency.Covers.B_COVERS_A),
        }),
    ),
    # (starts, equals) a touches b's left, bottom and top sides.
    Case(
        name="inside-three-sides",
        a=Rectangle(0, 0, 2, 4),
        b=Rectangle(0, 0, 4, 4),
        intersection=frozenset(),
        containment=Containment.B_CONTAINS_A,
        adjacency=frozenset({
            ProperAdjacency(Segment(V, low_endpoint=0, high_endpoint=4,
                                    fixed_coordinate=0)),
            SubLineAdjacency(Segment(H, low_endpoint=0, high_endpoint=2,
                                     fixed_coordinate=0), covers=SubLineAdjacency.Covers.B_COVERS_A),
            SubLineAdjacency(Segment(H, low_endpoint=0, high_endpoint=2,
                                     fixed_coordinate=4), covers=SubLineAdjacency.Covers.B_COVERS_A),
        }),
    ),
    # (during, during) a is inside b without touching it.
    Case(
        name="strictly-inside",
        a=Rectangle(1, 1, 2, 2),
        b=Rectangle(0, 0, 4, 4),
        intersection=frozenset(),
        containment=Containment.B_CONTAINS_A,
        adjacency=frozenset(),
    ),
    # (during, equals) a spans b's full height, touching the bottom and top.
    Case(
        name="inside-full-height",
        a=Rectangle(1, 0, 2, 4),
        b=Rectangle(0, 0, 4, 4),
        intersection=frozenset(),
        containment=Containment.B_CONTAINS_A,
        adjacency=frozenset({
            SubLineAdjacency(Segment(H, low_endpoint=1, high_endpoint=2,
                                     fixed_coordinate=0), covers=SubLineAdjacency.Covers.B_COVERS_A),
            SubLineAdjacency(Segment(H, low_endpoint=1, high_endpoint=2,
                                     fixed_coordinate=4), covers=SubLineAdjacency.Covers.B_COVERS_A),
        }),
    ),
    # --- Equal.
    # (equals, equals) Identical rectangles.
    Case(
        name="equal",
        a=Rectangle(0, 0, 4, 4),
        b=Rectangle(0, 0, 4, 4),
        intersection=frozenset(),
        containment=Containment.EQUAL,
        adjacency=frozenset({
            ProperAdjacency(Segment(V, low_endpoint=0, high_endpoint=4,
                                    fixed_coordinate=0)),
            ProperAdjacency(Segment(H, low_endpoint=0, high_endpoint=4,
                                    fixed_coordinate=0)),
            ProperAdjacency(Segment(H, low_endpoint=0, high_endpoint=4,
                                    fixed_coordinate=4)),
            ProperAdjacency(Segment(V, low_endpoint=0, high_endpoint=4,
                                    fixed_coordinate=4)),
        }),
    ),
]
