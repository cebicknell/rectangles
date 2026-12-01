import pytest

from rectangles import intersection, containment, adjacency
from relation_cases.expansion_transforms import expand
from relation_cases.relation_base_cases import BASE_CASES, Case
from util import draw

EXPANDED_CASES = expand(BASE_CASES)


@pytest.mark.parametrize("case", EXPANDED_CASES, ids=lambda c: c.name)
def test_intersection(case: Case):
    result = intersection(case.a, case.b)
    assert result == case.intersection, "\n" + draw(case.a, case.b)


@pytest.mark.parametrize("case", EXPANDED_CASES, ids=lambda c: c.name)
def test_containment(case: Case):
    result = containment(case.a, case.b)
    assert result == case.containment, "\n" + draw(case.a, case.b)


@pytest.mark.parametrize("case", EXPANDED_CASES, ids=lambda c: c.name)
def test_adjacency(case: Case):
    result = adjacency(case.a, case.b)
    assert result == case.adjacency, "\n" + draw(case.a, case.b)
