import pytest

from rectangles import intersection
from relation_cases.expansion_transforms import expand
from relation_cases.relation_base_cases import BASE_CASES, Case
from util import draw


@pytest.mark.parametrize("case", expand(BASE_CASES), ids=lambda c: c.name)
def test_intersection(case: Case):
    result = intersection(case.a, case.b)
    assert result == case.intersection, "\n" + draw(case.a, case.b)
