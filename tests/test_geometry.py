import pytest
from rectangles import Rectangle, Point, Segment


@pytest.mark.parametrize(
    "bottom_left, top_right",
    [
        pytest.param(Point(1, 0), Point(3, 2), id="positive-coordinates"),
        pytest.param(Point(-3, -2), Point(-1, 0), id="negative-coordinates"),
        pytest.param(Point(-1, -1), Point(1, 1), id="cross-neg-pos"),
        pytest.param(Point(0, 0), Point(1, 1), id="smallest"),
    ]
)
def test_valid_rectangle(bottom_left: Point, top_right: Point):
    rect = Rectangle.from_corners(bottom_left, top_right)
    assert rect.x_min == bottom_left.x
    assert rect.y_min == bottom_left.y
    assert rect.x_max == top_right.x
    assert rect.y_max == top_right.y


# When both the x and y coordinates are invalid, the x check runs first,
# so the error mentions the x-coordinate.
@pytest.mark.parametrize(
    "bottom_left, top_right, expected_message",
    [
        pytest.param(Point(0, 0), Point(0, 2),
                     "x-coordinate", id="zero-width"),
        pytest.param(Point(0, 0), Point(2, 0),
                     "y-coordinate", id="zero-height"),
        pytest.param(Point(0, 0), Point(0, 0),
                     "x-coordinate", id="zero-width-and-height"),
        pytest.param(Point(3, 0), Point(1, 2),
                     "x-coordinate", id="x-out-of-order"),
        pytest.param(Point(0, 2), Point(2, 0),
                     "y-coordinate", id="y-out-of-order"),
        pytest.param(Point(3, 2), Point(1, 0),
                     "x-coordinate", id="both-out-of-order"),
    ]
)
def test_invalid_rectangle(bottom_left: Point, top_right: Point, expected_message: str):
    with pytest.raises(ValueError, match=expected_message):
        Rectangle.from_corners(bottom_left, top_right)


def test_rectangle_equality():
    rectA = Rectangle.from_corners(Point(0, 0), Point(2, 2))
    rectB = Rectangle.from_corners(Point(0, 0), Point(2, 2))
    assert rectA == rectB


@pytest.mark.parametrize(
    "other", [
        pytest.param(Rectangle.from_corners(
            Point(-1, 0), Point(2, 2)), id="x_min-differs"),
        pytest.param(Rectangle.from_corners(
            Point(0, -1), Point(2, 2)), id="y_min-differs"),
        pytest.param(Rectangle.from_corners(
            Point(0, 0), Point(3, 2)), id="x_max-differs"),
        pytest.param(Rectangle.from_corners(
            Point(0, 0), Point(2, 3)), id="y_max-differs"),
        pytest.param(Rectangle.from_corners(
            Point(1, 1), Point(3, 3)), id="same-size-shifted"),
    ]
)
def test_rectangle_inequality(other: Rectangle):
    base = Rectangle.from_corners(Point(0, 0), Point(2, 2))
    assert base != other


# Shared edges count as contained, so a rectangle contains itself.
@pytest.mark.parametrize(
    "inner, expected",
    [
        pytest.param(Rectangle(1, 1, 3, 3), True, id="strictly-inside"),
        pytest.param(Rectangle(0, 1, 2, 3), True, id="sharing-one-edge"),
        pytest.param(Rectangle(0, 0, 2, 2), True, id="sharing-two-edges"),
        pytest.param(Rectangle(0, 0, 4, 2), True, id="sharing-three-edges"),
        pytest.param(Rectangle(0, 0, 4, 4), True, id="itself"),
        pytest.param(Rectangle(1, 1, 3, 5), False, id="sticking-out-by-one"),
        pytest.param(Rectangle(-1, -1, 5, 5), False, id="larger"),
        pytest.param(Rectangle(5, 5, 6, 6), False, id="apart"),
    ]
)
def test_rectangle_contains(inner: Rectangle, expected: bool):
    outer = Rectangle(0, 0, 4, 4)
    assert outer.contains(inner) == expected


@pytest.mark.parametrize(
    "low, high",
    [
        pytest.param(2, 2, id="zero-length"),
        pytest.param(3, 1, id="endpoints-reversed"),
    ]
)
def test_invalid_segment(low: int, high: int):
    with pytest.raises(ValueError, match="length must be positive"):
        Segment.vertical(x=0, y_low=low, y_high=high)


# Both segments are on the line x = 0 unless the case says otherwise. Each
# case is checked in both orders, since overlap should not depend on order.
@pytest.mark.parametrize(
    "first, second, expected",
    [
        pytest.param(Segment.vertical(x=0, y_low=0, y_high=4),
                     Segment.vertical(x=0, y_low=0, y_high=4),
                     Segment.vertical(x=0, y_low=0, y_high=4),
                     id="identical"),
        pytest.param(Segment.vertical(x=0, y_low=0, y_high=4),
                     Segment.vertical(x=0, y_low=1, y_high=3),
                     Segment.vertical(x=0, y_low=1, y_high=3),
                     id="one-inside-the-other"),
        pytest.param(Segment.vertical(x=0, y_low=0, y_high=4),
                     Segment.vertical(x=0, y_low=0, y_high=2),
                     Segment.vertical(x=0, y_low=0, y_high=2),
                     id="one-inside-sharing-an-end"),
        pytest.param(Segment.vertical(x=0, y_low=0, y_high=3),
                     Segment.vertical(x=0, y_low=2, y_high=5),
                     Segment.vertical(x=0, y_low=2, y_high=3),
                     id="staggered"),
        pytest.param(Segment.horizontal(y=1, x_low=0, x_high=3),
                     Segment.horizontal(y=1, x_low=2, x_high=5),
                     Segment.horizontal(y=1, x_low=2, x_high=3),
                     id="staggered-horizontal"),
        pytest.param(Segment.vertical(x=0, y_low=0, y_high=2),
                     Segment.vertical(x=0, y_low=2, y_high=4),
                     None,
                     id="touching-end-to-end"),
        pytest.param(Segment.vertical(x=0, y_low=0, y_high=2),
                     Segment.vertical(x=0, y_low=3, y_high=4),
                     None,
                     id="gap-between"),
        pytest.param(Segment.vertical(x=0, y_low=0, y_high=4),
                     Segment.vertical(x=1, y_low=0, y_high=4),
                     None,
                     id="parallel-on-different-lines"),
        pytest.param(Segment.vertical(x=2, y_low=0, y_high=4),
                     Segment.horizontal(y=2, x_low=0, x_high=4),
                     None,
                     id="perpendicular-crossing"),
    ]
)
def test_segment_overlap(first: Segment, second: Segment, expected: Segment | None):
    assert first.overlap(second) == expected
    assert second.overlap(first) == expected
