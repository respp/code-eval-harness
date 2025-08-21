from itertools import combinations

import pytest

from code_eval.passk import pass_at_k


def brute_force(n: int, c: int, k: int) -> float:
    samples = [True] * c + [False] * (n - c)
    picks = list(combinations(samples, k))
    return sum(any(p) for p in picks) / len(picks)


@pytest.mark.parametrize("n,c,k", [(5, 0, 1), (5, 1, 1), (5, 2, 3), (10, 3, 5), (6, 5, 2)])
def test_matches_brute_force(n, c, k):
    assert pass_at_k(n, c, k) == pytest.approx(brute_force(n, c, k))


def test_pass_at_1_is_the_plain_success_rate():
    assert pass_at_k(20, 7, 1) == pytest.approx(7 / 20)


def test_certain_when_fewer_wrong_samples_than_k():
    assert pass_at_k(5, 4, 2) == 1.0


def test_zero_when_nothing_passed():
    assert pass_at_k(10, 0, 10) == 0.0


@pytest.mark.parametrize("n,c,k", [(5, 6, 1), (5, -1, 1), (5, 2, 0), (5, 2, 6)])
def test_rejects_bad_arguments(n, c, k):
    with pytest.raises(ValueError):
        pass_at_k(n, c, k)
