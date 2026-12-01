# Rectangles Exercise Submission

Brief: Program to analyze spatial relationships between rectangles

## Requirements

- Python 3.11 or newer

## Setup

```
python3 --version   # must be 3.11 or newer
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Running the program

With the virtual environment active, pass two rectangles. Each one is its bottom-left and top-right corners as four comma-separated integers, `x_min,y_min,x_max,y_max`. The first rectangle is called `a` in the output and the second `b`.

```
python main.py 0,0,2,4 0,0,4,2
```

```
Intersection: (2, 2)
Adjacency:
  sub-line along y = 0, from x = 0 to x = 2 (a's side lies within b's)
  sub-line along x = 0, from y = 0 to y = 2 (b's side lies within a's)
```

The program prints one line per relation that applies, or `Disjoint` if none do.

- If a rectangle starts with a negative number, put `--` before the rectangles so it isn't read as an option: `python main.py -- -2,0,2,4 0,0,4,4`
- `--draw` also prints a text picture of the two rectangles. It is a debugging aid, not part of the required output.
- `python main.py --help` shows the full usage.

## Running the tests

With the virtual environment active:

```
pytest
```

## Assumptions and Spec

Given some open-endedness in the definitions and modeling for rectangle relationships, this section decides a set of assumptions and firmer definitions that help to scope and derive a final list of requirements.

### Spatial Model

1. <b>The model uses a 2D, coordinate space layout.</b>
2. <b>Valid coordinates in this model are integers.</b>
   explain: Units are arbitrary. One integer step is treated as the smallest unit, since only the relative positions matter. Integers keep input validation, tests, and output simple.
3. <b>Rectangles are rotationally aligned with the axes.</b>
   explain: The sides of valid rectangles are parallel to the x and y axes. This is a decision for the scope of the problem, since the spec does not mention the possibility or restriction of rotation and every appendix example is of two rectangles that are axis-aligned. This is a candidate for potential expansion.
4. <b>A rectangle can then be defined by 2 points.</b>
   explain: What follows from 1 and 3 is that a rectangle for this spatial analysis can be defined by the coordinates of its bottom left corner and its top right corner.

### Relationship Definitions

Note: There are a few possible interpretations of the definitions, specifically how they apply in certain edge cases. I've chosen an interpretation in which the intersection, containment, and adjacency definitions are not mutually exclusive.

1. <b>Intersection: Any single point shared between a pair of sides from two rectangles. This includes corners touching with no other positive side sharing.</b>
   explain: Counting all the cases of shared single points as intersection. Adjacent sides could in theory be considered intersection, but I have decided to separate them and return the relevant overlap for shared sides in the adjacency result only. That includes the endpoints of a shared side, so those points are not also reported as intersections with the perpendicular sides.
2. <b>Containment: Any two rectangles where one is fully "covered" by the other. This includes when they share one or more sides.</b>
   explain: In addition to rectangles in which one's boundaries are strictly "outside" the other's, this also counts those where the boundaries share a line. In other words an adjacency-containment case. This case is not shown in the appendix but there is no clarification on the boundary condition for definition of "wholly contained" (ie whether the comparison is > or >=).
3. <b>Adjacency: Any sharing of part of a side between rectangles (more than a single point), even when their interiors overlap.</b>
   explain: The spec's adjacency definition only mentions the sharing of a side. Appendix 3 does only show adjacency cases where the rectangles themselves do not overlap, but this model will consider all cases, and specify the adjacent-contained and adjacent-intersecting rectangles with the relevant overlap details.
4. <b>Equal Rectangles: Rectangles with the same corner coordinates.</b>

### Resulting Requirements

1. The program will accept and validate two axis-aligned rectangle definitions in the form of their coordinate pairs.
   - If the input is structurally invalid an error message with the help page will be returned.
   - If the input is semantically invalid an error with an explanation will be returned.
     - Zero-width, zero-height, corners in the wrong order
2. Based on the relationship definitions above, the program will analyze the input rectangles and return a result that lists every relationship that applies. If none apply, it will return that they are disjoint.
   - <b>Intersection:</b> Will return the set of points where a pair of sides meets at exactly one point, excluding points on a shared side (those belong to the adjacency result). A point is listed once, even if several pairs of sides meet there.
   - <b>Containment:</b> Will return which input rectangle contains the other.
   - <b>Adjacency:</b> Will return the shared side(s) and the sub-classification of adjacency for each shared side (proper, sub-line, partial).
     - Sub-line will say which rectangle's side is completely overlapped by the other's side.
   - <b>Equality:</b> Equal rectangles are reported under containment as equal, since each contains the other. Their adjacency result lists all four sides as proper, since they share every side in full.
   - <b>Disjoint:</b> When none of the above apply, the program will return that the rectangles are disjoint.

Written by: Corey Bicknell
