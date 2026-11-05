"""Unit tests for get_std_from_frequency_histogram."""
import numpy as np
import pandas as pd
import pytest

# Adjust the import path to wherever the function lives in your project.
from dataframe_init import BINS_NUM, get_std_from_frequency_histogram


def make_frequencies(**nonzero_bins) -> pd.Series:
    """Build a BINS_NUM-long frequency Series; keys like b0=5 set bin 0 to 5."""
    data = np.zeros(BINS_NUM)
    for key, value in nonzero_bins.items():
        data[int(key[1:])] = value
    return pd.Series(data)


def bin_centers(min_value: float, max_value: float) -> np.ndarray:
    bin_width = (max_value - min_value) / BINS_NUM
    return min_value + bin_width * (np.arange(BINS_NUM) + 0.5)


class TestGetStdFromFrequencyHistogram:
    def test_all_mass_in_single_bin_gives_zero(self):
        frequencies = make_frequencies(b3=100)

        result = get_std_from_frequency_histogram(frequencies, 0.0, 10.0)

        assert result == pytest.approx(0.0, abs=1e-12)

    @pytest.mark.parametrize("bin_index", [0, BINS_NUM // 2, BINS_NUM - 1])
    def test_single_bin_gives_zero_regardless_of_position(self, bin_index):
        frequencies = make_frequencies(**{f"b{bin_index}": 7})

        result = get_std_from_frequency_histogram(frequencies, -5.0, 5.0)

        assert result == pytest.approx(0.0, abs=1e-12)

    def test_two_equal_extreme_bins(self):
        min_value, max_value = 0.0, 10.0
        frequencies = make_frequencies(b0=1, **{f"b{BINS_NUM - 1}": 1})
        bin_width = (max_value - min_value) / BINS_NUM
        # Centers are (max - min - bin_width) apart; std of two equal points is half that.
        expected = (max_value - min_value - bin_width) / 2

        result = get_std_from_frequency_histogram(frequencies, min_value, max_value)

        assert result == pytest.approx(expected)

    def test_uniform_histogram_matches_closed_form(self):
        min_value, max_value = 0.0, 100.0
        frequencies = pd.Series(np.ones(BINS_NUM))
        bin_width = (max_value - min_value) / BINS_NUM
        # Std of a discrete uniform distribution over N equally spaced points.
        expected = bin_width * np.sqrt((BINS_NUM**2 - 1) / 12)

        result = get_std_from_frequency_histogram(frequencies, min_value, max_value)

        assert result == pytest.approx(expected)

    def test_matches_numpy_std_on_expanded_data(self):
        rng = np.random.default_rng(seed=42)
        counts = rng.integers(0, 50, size=BINS_NUM)
        counts[0] = max(counts[0], 1)  # guarantee non-empty histogram
        min_value, max_value = -3.0, 12.0
        expanded = np.repeat(bin_centers(min_value, max_value), counts)
        expected = np.std(expanded)  # population std (ddof=0)

        result = get_std_from_frequency_histogram(pd.Series(counts), min_value, max_value)

        assert result == pytest.approx(expected)

    def test_symmetric_histogram_is_invariant_to_mirroring(self):
        rng = np.random.default_rng(seed=1)
        counts = rng.integers(1, 20, size=BINS_NUM).astype(float)
        mirrored = counts[::-1]

        original = get_std_from_frequency_histogram(pd.Series(counts), 0.0, 1.0)
        flipped = get_std_from_frequency_histogram(pd.Series(mirrored), 0.0, 1.0)

        assert original == pytest.approx(flipped)

    def test_scaling_all_frequencies_does_not_change_result(self):
        rng = np.random.default_rng(seed=7)
        counts = rng.integers(1, 20, size=BINS_NUM).astype(float)

        base = get_std_from_frequency_histogram(pd.Series(counts), 0.0, 10.0)
        scaled = get_std_from_frequency_histogram(pd.Series(counts * 1000), 0.0, 10.0)

        assert scaled == pytest.approx(base)

    def test_shifting_value_range_does_not_change_result(self):
        counts = pd.Series(np.arange(1, BINS_NUM + 1, dtype=float))

        base = get_std_from_frequency_histogram(counts, 0.0, 10.0)
        shifted = get_std_from_frequency_histogram(counts, 1000.0, 1010.0)

        assert shifted == pytest.approx(base)

    @pytest.mark.parametrize("factor", [0.5, 2.0, 10.0])
    def test_result_scales_linearly_with_value_range(self, factor):
        counts = pd.Series(np.arange(1, BINS_NUM + 1, dtype=float))

        base = get_std_from_frequency_histogram(counts, 0.0, 10.0)
        scaled = get_std_from_frequency_histogram(counts, 0.0, 10.0 * factor)

        assert scaled == pytest.approx(base * factor)

    def test_result_is_non_negative(self):
        rng = np.random.default_rng(seed=3)
        counts = pd.Series(rng.integers(0, 100, size=BINS_NUM).astype(float) + 1)

        result = get_std_from_frequency_histogram(counts, -50.0, 50.0)

        assert result >= 0

    def test_returns_numpy_floating_scalar(self):
        counts = pd.Series(np.ones(BINS_NUM))

        result = get_std_from_frequency_histogram(counts, 0.0, 1.0)

        assert isinstance(result, np.floating)

    def test_accepts_series_with_non_default_index(self):
        counts = pd.Series(np.ones(BINS_NUM), index=[f"bin_{i}" for i in range(BINS_NUM)])
        default_index = pd.Series(np.ones(BINS_NUM))

        result = get_std_from_frequency_histogram(counts, 0.0, 10.0)
        expected = get_std_from_frequency_histogram(default_index, 0.0, 10.0)

        assert result == pytest.approx(expected)

    def test_zero_width_range_gives_zero(self):
        counts = pd.Series(np.ones(BINS_NUM))

        result = get_std_from_frequency_histogram(counts, 5.0, 5.0)

        assert result == pytest.approx(0.0, abs=1e-12)

    def test_all_zero_frequencies_raises(self):
        counts = pd.Series(np.zeros(BINS_NUM))

        with pytest.raises(ZeroDivisionError):
            get_std_from_frequency_histogram(counts, 0.0, 10.0)

    def test_frequencies_length_mismatch_raises(self):
        counts = pd.Series(np.ones(BINS_NUM + 1))

        with pytest.raises((TypeError, ValueError)):
            get_std_from_frequency_histogram(counts, 0.0, 10.0)

    def test_negative_total_weight_is_not_silently_accepted(self):
        # Weights that sum to zero (but are not all zero) cannot be normalised.
        data = np.zeros(BINS_NUM)
        data[0], data[1] = 1.0, -1.0

        with pytest.raises(ZeroDivisionError):
            get_std_from_frequency_histogram(pd.Series(data), 0.0, 10.0)