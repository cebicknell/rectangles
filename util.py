"""Developer helpers for working on this project; not part of the program."""

from rectangles import Rectangle

# Box-drawing character for each set of directions a line leaves a point in.
_LINES = {
    frozenset("lr"): "─", frozenset("ud"): "│",
    frozenset("ru"): "└", frozenset("lu"): "┘",
    frozenset("rd"): "┌", frozenset("ld"): "┐",
    frozenset("lru"): "┴", frozenset("lrd"): "┬",
    frozenset("udr"): "├", frozenset("udl"): "┤",
    frozenset("lrud"): "┼",
}


def draw(*rectangles: Rectangle) -> str:
    """Draw rectangles as line boxes in text, to see what a test case looks like.

    Each row is one y unit (y points up) and each x unit is two characters
    wide, so squares look roughly square. Where boxes share or cross a side,
    the lines join.

    Written with an AI assistant as a debugging aid.
    """
    x_min = min(r.x_min for r in rectangles)
    x_max = max(r.x_max for r in rectangles)
    y_min = min(r.y_min for r in rectangles)
    y_max = max(r.y_max for r in rectangles)

    # For each integer point, the directions (l, r, u, d) a side leaves it in.
    directions: dict[tuple[int, int], set[str]] = {}
    for r in rectangles:
        for x in range(r.x_min, r.x_max + 1):
            for y in (r.y_min, r.y_max):
                d = directions.setdefault((x, y), set())
                if x > r.x_min:
                    d.add("l")
                if x < r.x_max:
                    d.add("r")
        for y in range(r.y_min, r.y_max + 1):
            for x in (r.x_min, r.x_max):
                d = directions.setdefault((x, y), set())
                if y > r.y_min:
                    d.add("d")
                if y < r.y_max:
                    d.add("u")

    lines: list[str] = []
    for y in range(y_max, y_min - 1, -1):
        row = ""
        for x in range(x_min, x_max + 1):
            d = directions.get((x, y), set())
            row += _LINES.get(frozenset(d), " ")
            # The character between this point and the next one to the right.
            row += "─" if "r" in d else " "
        lines.append(f"{y:>3} {row.rstrip()}")
    lines.append("    " + "".join(f"{x:<2}" for x in range(x_min, x_max + 1)))
    return "\n".join(lines)
