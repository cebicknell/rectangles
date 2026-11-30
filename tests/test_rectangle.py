import pytest
from rectangles import Rectangle, Point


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
