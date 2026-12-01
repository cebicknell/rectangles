"""Command-line program: analyze how two rectangles relate.

Usage: python main.py X_MIN,Y_MIN,X_MAX,Y_MAX X_MIN,Y_MIN,X_MAX,Y_MAX [--draw]

The first rectangle is called a and the second b in the output.
"""
import argparse
import sys

from rectangles import (AdjacencyKind, Containment, Point, Rectangle,
                        Segment, SharedSide, adjacency, containment,
                        intersection)
from util import draw

Coords = tuple[int, int, int, int]


class Parser(argparse.ArgumentParser):
    """Prints the full help page, not just the usage line, on bad input."""

    def error(self, message: str):  # type: ignore[override]
        self.print_help(sys.stderr)
        self.exit(2, f"\nerror: {message}\n")


def parse_coords(text: str) -> Coords:
    """Parse "x_min,y_min,x_max,y_max" into four integers.

    Only checks the shape of the input. Whether the numbers form a valid
    rectangle is checked when the Rectangle is built.
    """
    parts = text.split(",")
    if len(parts) != 4:
        raise argparse.ArgumentTypeError(
            f"expected 4 comma-separated integers, got {text!r}")
    try:
        x_min, y_min, x_max, y_max = (int(p) for p in parts)
    except ValueError:
        raise argparse.ArgumentTypeError(
            f"coordinates must be integers, got {text!r}") from None
    return x_min, y_min, x_max, y_max


def describe_point(p: Point) -> str:
    return f"({p.x}, {p.y})"


def describe_segment(s: Segment) -> str:
    if s.orientation == Segment.Orientation.VERTICAL:
        return f"x = {s.fixed_coordinate}, from y = {s.low_endpoint} to y = {s.high_endpoint}"
    return f"y = {s.fixed_coordinate}, from x = {s.low_endpoint} to x = {s.high_endpoint}"


def describe_shared_side(s: SharedSide) -> str:
    text = f"{s.kind.value.replace('_', '-')} along {describe_segment(s.overlap)}"
    if s.kind == AdjacencyKind.SUB_LINE:
        inner, outer = ("a", "b") if s.covered == "a" else ("b", "a")
        text += f" ({inner}'s side lies within {outer}'s)"
    return text


def report(a: Rectangle, b: Rectangle) -> str:
    """Return the text listing every relation between a and b.

    Equal rectangles are reported only as equal. They also contain each other
    and share all four sides, but listing that would add nothing.
    """
    if a == b:
        return "Equal: a and b are the same rectangle"

    lines: list[str] = []
    points = intersection(a, b)
    if points:
        lines.append("Intersection: " +
                     ", ".join(describe_point(p) for p in sorted(points, key=lambda p: (p.x, p.y))))

    contained = containment(a, b)
    if contained == Containment.A_CONTAINS_B:
        lines.append("Containment: a contains b")
    elif contained == Containment.B_CONTAINS_A:
        lines.append("Containment: b contains a")

    shared = adjacency(a, b)
    if shared:
        lines.append("Adjacency:")
        for s in sorted(shared, key=lambda s: (s.overlap.orientation.value,
                                               s.overlap.fixed_coordinate,
                                               s.overlap.low_endpoint)):
            lines.append("  " + describe_shared_side(s))

    if not lines:
        return "Disjoint: no intersection, containment, or adjacency"
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    parser = Parser(
        description="Analyze how two axis-aligned rectangles relate: "
                    "intersection, containment and adjacency.",
        epilog="Each rectangle is its bottom-left and top-right corners as "
               "four integers, for example 0,0,4,4. If a rectangle starts with "
               "a negative number, put -- before the rectangles: "
               "python main.py -- -2,0,2,4 0,0,4,4")
    parser.add_argument("a", type=parse_coords, metavar="X_MIN,Y_MIN,X_MAX,Y_MAX",
                        help="the first rectangle, called a in the output")
    parser.add_argument("b", type=parse_coords, metavar="X_MIN,Y_MIN,X_MAX,Y_MAX",
                        help="the second rectangle, called b in the output")
    # Debugging flag: prints a text picture of the two rectangles. Not part of
    # the spec's required output.
    parser.add_argument("--draw", action="store_true",
                        help="also print a text picture of the rectangles (debug aid)")
    args = parser.parse_args(argv)

    rectangles: dict[str, Rectangle] = {}
    for name, coords in (("a", args.a), ("b", args.b)):
        try:
            rectangles[name] = Rectangle(*coords)
        except ValueError as e:
            print(f"error: rectangle {name} is invalid: {e}", file=sys.stderr)
            return 1
    a, b = rectangles["a"], rectangles["b"]

    print(report(a, b))
    if args.draw:
        print()
        print(draw(a, b))
    return 0


if __name__ == "__main__":
    sys.exit(main())
