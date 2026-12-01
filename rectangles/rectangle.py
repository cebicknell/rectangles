from dataclasses import dataclass
from typing import Self
from enum import Enum


@dataclass(frozen=True)
class Point:
    x: int
    y: int


@dataclass(frozen=True)
class Side:
    """A horizontal or vertical side of a rectangle.

    fixed_coordinate is the x of a vertical side or the y of a horizontal side.
    The side runs from low_endpoint to high_endpoint along the other axis.
    """
    class Orientation(Enum):
        HORIZONTAL = "horizontal"
        VERTICAL = "vertical"
    orientation: Orientation
    low_endpoint: int
    high_endpoint: int
    fixed_coordinate: int


@dataclass(frozen=True)
class Rectangle:
    """An axis-aligned rectangle with integer coordinates.

    (x_min, y_min) is the bottom-left corner and (x_max, y_max) is the
    top-right corner. Creating a rectangle raises ValueError unless
    x_min < x_max and y_min < y_max, so every Rectangle has a positive width
    and height.
    """

    x_min: int
    y_min: int
    x_max: int
    y_max: int

    @classmethod
    def from_corners(cls, bottom_left: Point, top_right: Point) -> Self:
        """Build a rectangle from its bottom-left and top-right corners.

        Raises ValueError if the corners don't form a valid rectangle.
        """
        return cls(bottom_left.x, bottom_left.y, top_right.x, top_right.y)

    def __post_init__(self):
        self._validate()

    def _validate(self):
        if self.x_min >= self.x_max:
            raise ValueError(
                "Bottom-left x-coordinate must be less than the top-right x-coordinate (width must be positive)")
        if self.y_min >= self.y_max:
            raise ValueError(
                "Bottom-left y-coordinate must be less than top-right y-coordinate (height must be positive)")

    def contains(self, other: "Rectangle") -> bool:
        """Returns if self fully contains (covers) other"""
        return (self.x_min <= other.x_min
                and self.x_max >= other.x_max
                and self.y_min <= other.y_min
                and self.y_max >= other.y_max)

    @property
    def bottom_left_corner(self) -> Point:
        return Point(self.x_min, self.y_min)

    @property
    def top_left_corner(self) -> Point:
        return Point(self.x_min, self.y_max)

    @property
    def top_right_corner(self) -> Point:
        return Point(self.x_max, self.y_max)

    @property
    def bottom_right_corner(self) -> Point:
        return Point(self.x_max, self.y_min)

    @property
    def left_side(self) -> Side:
        return Side(orientation=Side.Orientation.VERTICAL, low_endpoint=self.y_min,
                    high_endpoint=self.y_max, fixed_coordinate=self.x_min)

    @property
    def right_side(self) -> Side:
        return Side(orientation=Side.Orientation.VERTICAL, low_endpoint=self.y_min,
                    high_endpoint=self.y_max, fixed_coordinate=self.x_max)

    @property
    def bottom_side(self) -> Side:
        return Side(orientation=Side.Orientation.HORIZONTAL, low_endpoint=self.x_min,
                    high_endpoint=self.x_max, fixed_coordinate=self.y_min)

    @property
    def top_side(self) -> Side:
        return Side(orientation=Side.Orientation.HORIZONTAL, low_endpoint=self.x_min,
                    high_endpoint=self.x_max, fixed_coordinate=self.y_max)

    @property
    def vertical_sides(self) -> tuple[Side, Side]:
        return self.left_side, self.right_side

    @property
    def horizontal_sides(self) -> tuple[Side, Side]:
        return self.bottom_side, self.top_side
