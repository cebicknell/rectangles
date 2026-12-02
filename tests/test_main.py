import pytest

from main import main, report
from rectangles import (Adjacency, Containment, PartialAdjacency, Point, ProperAdjacency,
                        Segment, SubLineAdjacency)

Covers = SubLineAdjacency.Covers


# --- report(): formats relation results it is given. Computing the results is
# tested in test_relations.py, so these build the results directly.

def test_report_intersection_points_sorted():
    assert report({Point(3, 2), Point(2, 3), Point(2, 1)}, None, set()) == \
        "Intersection: (2, 1), (2, 3), (3, 2)"


@pytest.mark.parametrize("contained, text", [
    (Containment.A_CONTAINS_B, "Containment: a contains b"),
    (Containment.B_CONTAINS_A, "Containment: b contains a"),
    (Containment.EQUAL, "Containment: a and b are equal (each contains the other)"),
])
def test_report_containment(contained: Containment, text: str):
    assert report(set(), contained, set()) == text


def test_report_adjacency_kinds():
    side = Segment.vertical(x=2, y_low=0, y_high=4)
    assert report(set(), None, {ProperAdjacency(side)}) == \
        "Adjacency:\n  proper along x = 2, from y = 0 to y = 4"
    assert report(set(), None, {PartialAdjacency(side)}) == \
        "Adjacency:\n  partial along x = 2, from y = 0 to y = 4"
    assert report(set(), None, {SubLineAdjacency(side, Covers.A_COVERS_B)}) == \
        "Adjacency:\n  sub-line along x = 2, from y = 0 to y = 4 (b's side lies within a's)"
    assert report(set(), None, {SubLineAdjacency(side, Covers.B_COVERS_A)}) == \
        "Adjacency:\n  sub-line along x = 2, from y = 0 to y = 4 (a's side lies within b's)"


def test_report_adjacency_sorted_horizontal_first_then_by_position():
    adjacent: set[Adjacency] = {
        ProperAdjacency(Segment.vertical(x=4, y_low=0, y_high=4)),
        ProperAdjacency(Segment.vertical(x=0, y_low=0, y_high=4)),
        ProperAdjacency(Segment.horizontal(y=4, x_low=0, x_high=4)),
        ProperAdjacency(Segment.horizontal(y=0, x_low=0, x_high=4)),
    }
    assert report(set(), None, adjacent) == (
        "Adjacency:\n"
        "  proper along y = 0, from x = 0 to x = 4\n"
        "  proper along y = 4, from x = 0 to x = 4\n"
        "  proper along x = 0, from y = 0 to y = 4\n"
        "  proper along x = 4, from y = 0 to y = 4")


def test_report_lists_every_result_given():
    adjacent: set[Adjacency] = {PartialAdjacency(Segment.horizontal(y=0, x_low=2, x_high=3))}
    assert report({Point(2, 2)}, Containment.B_CONTAINS_A, adjacent) == (
        "Intersection: (2, 2)\n"
        "Containment: b contains a\n"
        "Adjacency:\n"
        "  partial along y = 0, from x = 2 to x = 3")


def test_report_disjoint_when_no_results():
    assert report(set(), None, set()) == \
        "Disjoint: no intersection, containment, or adjacency"


# --- main(): argument parsing, errors and exit codes. The first test also
# checks that main() computes the results and passes them to report().

def test_main_prints_report(capsys: pytest.CaptureFixture[str]):
    assert main(["0,0,4,4", "1,1,2,2"]) == 0
    assert capsys.readouterr().out == "Containment: a contains b\n"


def test_main_negative_coordinates_after_double_dash(capsys: pytest.CaptureFixture[str]):
    assert main(["--", "-4,-4,0,0", "-2,-2,-1,-1"]) == 0
    assert capsys.readouterr().out == "Containment: a contains b\n"


@pytest.mark.parametrize("argv, message", [
    pytest.param(["0,0,4", "1,1,2,2"], "expected 4 comma-separated integers",
                 id="too-few-numbers"),
    pytest.param(["0,0,a,4", "1,1,2,2"], "coordinates must be integers",
                 id="not-an-integer"),
    pytest.param(["0,0,4,4"], "the following arguments are required",
                 id="missing-rectangle"),
])
def test_main_structurally_invalid_shows_help(argv: list[str], message: str,
                                              capsys: pytest.CaptureFixture[str]):
    with pytest.raises(SystemExit) as exit_info:
        main(argv)
    assert exit_info.value.code == 2
    err = capsys.readouterr().err
    assert "positional arguments:" in err  # the full help page, not just usage
    assert message in err


@pytest.mark.parametrize("argv, rectangle_name", [
    pytest.param(["4,0,0,4", "1,1,2,2"], "a", id="corners-in-wrong-order"),
    pytest.param(["0,0,4,4", "1,1,1,2"], "b", id="zero-width"),
])
def test_main_semantically_invalid_explains(argv: list[str], rectangle_name: str,
                                            capsys: pytest.CaptureFixture[str]):
    assert main(argv) == 1
    err = capsys.readouterr().err
    assert f"rectangle {rectangle_name} is invalid" in err
    assert "must be less than" in err
