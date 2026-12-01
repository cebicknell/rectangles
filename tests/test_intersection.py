import pytest
from rectangles import Rectangle, Point, intersection
from util import draw


def assert_intersection(ra: Rectangle, rb: Rectangle, expected: set[Point]):
    # Swapping the order of the rectangles must give the same result. On
    # failure, the message draws both rectangles.
    for first, second in ((ra, rb), (rb, ra)):
        result = intersection(first, second)
        assert result == expected, "\n" + draw(first, second)


def assert_no_intersection(ra: Rectangle, rb: Rectangle):
    assert_intersection(ra, rb, set())


# Each case places rb one unit away from ra, the smallest gap possible with
# integer coordinates, so the rectangles come as close as they can without
# touching.
@pytest.mark.parametrize(
    "ra, rb",
    [
        pytest.param(Rectangle.from_corners(Point(0, 0), Point(2, 2)),
                     Rectangle.from_corners(Point(3, 0), Point(5, 2)),
                     id="side-by-side"),
        pytest.param(Rectangle.from_corners(Point(0, 0), Point(2, 2)),
                     Rectangle.from_corners(Point(0, 3), Point(2, 5)),
                     id="one-above-the-other"),
        pytest.param(Rectangle.from_corners(Point(0, 0), Point(2, 2)),
                     Rectangle.from_corners(Point(3, 1), Point(5, 4)),
                     id="side-by-side-shifted-up"),
        pytest.param(Rectangle.from_corners(Point(0, 0), Point(2, 2)),
                     Rectangle.from_corners(Point(3, 3), Point(5, 5)),
                     id="near-corner-diagonal-up-right"),
        pytest.param(Rectangle.from_corners(Point(0, 0), Point(2, 2)),
                     Rectangle.from_corners(Point(-3, 3), Point(-1, 5)),
                     id="near-corner-diagonal-up-left"),
    ]
)
def test_no_intersection_when_disjoint(ra: Rectangle, rb: Rectangle):
    assert_no_intersection(ra, rb)


# Points on a shared side, including both ends of the shared part, belong to
# the adjacency result, so they are not reported as intersections.
@pytest.mark.parametrize(
    "ra, rb",
    [
        pytest.param(Rectangle.from_corners(Point(0, 0), Point(2, 2)),
                     Rectangle.from_corners(Point(2, 0), Point(4, 2)),
                     id="full-side-left-right"),
        pytest.param(Rectangle.from_corners(Point(0, 0), Point(2, 2)),
                     Rectangle.from_corners(Point(0, 2), Point(2, 4)),
                     id="full-side-top-bottom"),
        pytest.param(Rectangle.from_corners(Point(0, 0), Point(3, 3)),
                     Rectangle.from_corners(Point(3, 1), Point(5, 2)),
                     id="rb-side-within-ra-side-left-right"),
        pytest.param(Rectangle.from_corners(Point(0, 0), Point(3, 3)),
                     Rectangle.from_corners(Point(1, 3), Point(2, 5)),
                     id="rb-side-within-ra-side-top-bottom"),
        pytest.param(Rectangle.from_corners(Point(0, 0), Point(2, 2)),
                     Rectangle.from_corners(Point(2, 1), Point(4, 3)),
                     id="sides-partially-overlap-left-right"),
        pytest.param(Rectangle.from_corners(Point(0, 0), Point(2, 2)),
                     Rectangle.from_corners(Point(1, 2), Point(3, 4)),
                     id="sides-partially-overlap-top-bottom"),
        # The interiors overlap from x = 2 to x = 4, but every point where the
        # sides meet is an end of the shared bottom or top side.
        pytest.param(Rectangle.from_corners(Point(0, 0), Point(4, 2)),
                     Rectangle.from_corners(Point(2, 0), Point(6, 2)),
                     id="interiors-overlap-sharing-top-and-bottom"),
    ]
)
def test_no_intersection_shared_side(ra: Rectangle, rb: Rectangle):
    assert_no_intersection(ra, rb)


# rb lies inside ra. When rb touches ra's sides, the touching parts are shared
# sides, which belong to the adjacency result, not the intersection result.
@pytest.mark.parametrize(
    "ra, rb",
    [
        pytest.param(Rectangle.from_corners(Point(0, 0), Point(4, 4)),
                     Rectangle.from_corners(Point(1, 1), Point(3, 3)),
                     id="strictly-inside"),
        pytest.param(Rectangle.from_corners(Point(0, 0), Point(4, 4)),
                     Rectangle.from_corners(Point(0, 1), Point(2, 3)),
                     id="touching-one-side"),
        pytest.param(Rectangle.from_corners(Point(0, 0), Point(4, 4)),
                     Rectangle.from_corners(Point(0, 0), Point(2, 2)),
                     id="touching-two-sides-in-corner"),
        pytest.param(Rectangle.from_corners(Point(0, 0), Point(4, 4)),
                     Rectangle.from_corners(Point(0, 0), Point(4, 2)),
                     id="touching-three-sides"),
        pytest.param(Rectangle.from_corners(Point(0, 0), Point(4, 4)),
                     Rectangle.from_corners(Point(0, 0), Point(4, 4)),
                     id="equal"),
    ]
)
def test_no_intersection_when_contained(ra: Rectangle, rb: Rectangle):
    assert_no_intersection(ra, rb)


# rb covers one corner of ra, so each rectangle has one corner inside the other
# and their sides cross at two points.
@pytest.mark.parametrize(
    "ra, rb, expected",
    [
        pytest.param(Rectangle.from_corners(Point(0, 0), Point(2, 2)),
                     Rectangle.from_corners(Point(1, 1), Point(3, 3)),
                     {Point(2, 1), Point(1, 2)},
                     id="rb-over-top-right-corner"),
        pytest.param(Rectangle.from_corners(Point(0, 0), Point(2, 2)),
                     Rectangle.from_corners(Point(1, -1), Point(3, 1)),
                     {Point(1, 0), Point(2, 1)},
                     id="rb-over-bottom-right-corner"),
    ]
)
def test_intersection_corner_overlap(ra: Rectangle, rb: Rectangle, expected: set[Point]):
    assert_intersection(ra, rb, expected)


# rb is narrower than ra and pokes into ra through one side without reaching the
# opposite side, so rb's two parallel sides cross that one side of ra.
@pytest.mark.parametrize(
    "ra, rb, expected",
    [
        pytest.param(Rectangle.from_corners(Point(0, 0), Point(4, 4)),
                     Rectangle.from_corners(Point(1, 3), Point(3, 5)),
                     {Point(1, 4), Point(3, 4)},
                     id="through-top-side"),
        pytest.param(Rectangle.from_corners(Point(0, 0), Point(4, 4)),
                     Rectangle.from_corners(Point(3, 1), Point(5, 3)),
                     {Point(4, 1), Point(4, 3)},
                     id="through-right-side"),
    ]
)
def test_intersection_through_one_side(ra: Rectangle, rb: Rectangle, expected: set[Point]):
    assert_intersection(ra, rb, expected)


# The rectangles touch only at one corner each. The README counts a shared
# corner as an intersection.
@pytest.mark.parametrize(
    "ra, rb, expected",
    [
        pytest.param(Rectangle.from_corners(Point(0, 0), Point(2, 2)),
                     Rectangle.from_corners(Point(2, 2), Point(4, 4)),
                     {Point(2, 2)},
                     id="rb-up-and-right"),
        pytest.param(Rectangle.from_corners(Point(0, 0), Point(2, 2)),
                     Rectangle.from_corners(Point(2, -2), Point(4, 0)),
                     {Point(2, 0)},
                     id="rb-down-and-right"),
    ]
)
def test_intersection_corner_touch(ra: Rectangle, rb: Rectangle, expected: set[Point]):
    assert_intersection(ra, rb, expected)


# A long, thin rb passes all the way through ra, sticking out on both ends, so
# its two long sides each cross two of ra's sides.
@pytest.mark.parametrize(
    "ra, rb, expected",
    [
        pytest.param(Rectangle.from_corners(Point(0, 0), Point(4, 4)),
                     Rectangle.from_corners(Point(1, -1), Point(2, 5)),
                     {Point(1, 0), Point(2, 0), Point(1, 4), Point(2, 4)},
                     id="vertical"),
        pytest.param(Rectangle.from_corners(Point(0, 0), Point(4, 4)),
                     Rectangle.from_corners(Point(-1, 1), Point(5, 2)),
                     {Point(0, 1), Point(0, 2), Point(4, 1), Point(4, 2)},
                     id="horizontal"),
    ]
)
def test_intersection_passes_through(ra: Rectangle, rb: Rectangle, expected: set[Point]):
    assert_intersection(ra, rb, expected)


# The rectangles share part of a side and also have sides that cross. The ends
# of the shared part are left out, but the real crossing is kept.
@pytest.mark.parametrize(
    "ra, rb, expected",
    [
        pytest.param(Rectangle.from_corners(Point(0, 0), Point(4, 4)),
                     Rectangle.from_corners(Point(0, 2), Point(2, 6)),
                     {Point(2, 4)},
                     id="shared-left-side-crossing-top"),
        pytest.param(Rectangle.from_corners(Point(0, 0), Point(4, 4)),
                     Rectangle.from_corners(Point(2, 0), Point(6, 2)),
                     {Point(4, 2)},
                     id="shared-bottom-side-crossing-right"),
    ]
)
def test_intersection_with_shared_side(ra: Rectangle, rb: Rectangle, expected: set[Point]):
    assert_intersection(ra, rb, expected)
