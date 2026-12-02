"""Test code for validating the relation test case generation.

Checks that the generated test cases cover every way two axis-aligned
rectangles can be placed relative to each other.
"""
import pytest
from enum import Enum, auto
from relation_cases.expansion_transforms import expand
from relation_cases.relation_base_cases import BASE_CASES


class AllenRelation(Enum):
    BEFORE = auto()
    MEETS = auto()
    OVERLAPS = auto()
    STARTS = auto()
    DURING = auto()
    FINISHES = auto()
    EQUALS = auto()
    FINISHED_BY = auto()
    CONTAINS = auto()
    STARTED_BY = auto()
    OVERLAPPED_BY = auto()
    MET_BY = auto()
    AFTER = auto()


def interval_relation(a_low: int, a_high: int, b_low: int,
                      b_high: int) -> AllenRelation:
    """Return which of the 13 Allen relations interval a has to interval b.

    Allen's 13 relations are every way two 1D intervals on a line can be placed
    relative to each other, for example "before", "meets" or "during".

    Used to label each axis of a test case's configuration, so that test cases
    with the same configuration can be recognized as duplicates.
    """
    if a_high < b_low:
        return AllenRelation.BEFORE
    if a_high == b_low:
        return AllenRelation.MEETS
    if b_high < a_low:
        return AllenRelation.AFTER
    if b_high == a_low:
        return AllenRelation.MET_BY
    # The intervals overlap, so compare their low ends and their high ends.
    low_order = (a_low > b_low) - (a_low < b_low)
    high_order = (a_high > b_high) - (a_high < b_high)
    return {
        (0, 0): AllenRelation.EQUALS,
        (0, -1): AllenRelation.STARTS,
        (0, 1): AllenRelation.STARTED_BY,
        (1, 0): AllenRelation.FINISHES,
        (-1, 0): AllenRelation.FINISHED_BY,
        (1, -1): AllenRelation.DURING,
        (-1, 1): AllenRelation.CONTAINS,
        (-1, -1): AllenRelation.OVERLAPS,
        (1, 1): AllenRelation.OVERLAPPED_BY,
    }[(low_order, high_order)]


def test_cases_cover_all_169_configurations():
    """A 'configuration' is an ordered pair of 1D Allen relations (X_RELATION, Y_RELATION)
    that defines a 2D relationship between two rectangles: a to b on the x-axis and a to b
    on the y-axis. For example, rectangle a directly left of rectangle b, touching it and
    the same height, is (MEETS, EQUALS). There are 13 x 13 = 169 of these configurations.

    The 24 base cases in relation_base_cases.py are expanded by rotating (x4), mirroring (x2),
    and swapping (x2). This results in 24 * 16 = 384 cases. Many of the configurations repeat
    ((MEETS, EQUALS) appears 4 times), in the expansion so collecting them into a set should
    result in the 169 distinct configurations.
    """
    configurations = {
        (
            interval_relation(c.a.x_min, c.a.x_max, c.b.x_min, c.b.x_max),
            interval_relation(c.a.y_min, c.a.y_max, c.b.y_min, c.b.y_max),
        )
        for c in expand(BASE_CASES)
    }
    assert len(configurations) == 169


@pytest.mark.manual
def test_draw_base_cases():
    """Not a real check: writes each base case's drawing and expected results
    to base_case_drawings.txt (git-ignored), for reviewing the test data by eye.
    Run with: pytest -m manual
    """

    from pathlib import Path
    from main import describe_point, describe_adjacency
    from util import draw
    DRAWINGS_FILE = Path(__file__).parent / "base_case_drawings.txt"

    blocks: list[str] = []
    for case in BASE_CASES:
        points = sorted(case.intersection, key=lambda p: (p.x, p.y))
        adjacent = sorted(case.adjacency, key=lambda s: (s.overlap.orientation.value,
                                                         s.overlap.fixed_coordinate,
                                                         s.overlap.low_endpoint))
        lines: list[str] = [
            f"== {case.name} ==",
            f"a = {case.a}",
            f"b = {case.b}",
            draw(case.a, case.b),
            "intersection: " + (", ".join(describe_point(p)
                                for p in points) or "none"),
            f"containment: {case.containment.value if case.containment else 'none'}",
            "adjacency:" + ("" if adjacent else " none"),
        ]
        lines += ["  " + describe_adjacency(adj) for adj in adjacent]
        blocks.append("\n".join(lines))
    DRAWINGS_FILE.write_text("\n\n".join(blocks) + "\n")
