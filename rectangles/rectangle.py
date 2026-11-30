from dataclasses import dataclass
from typing import Self


@dataclass(frozen=True)
class Point:
    x: int
    y: int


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
