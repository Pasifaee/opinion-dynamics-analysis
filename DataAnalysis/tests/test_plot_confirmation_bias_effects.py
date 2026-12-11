"""Tests of overall correctness of plot_confirmation_bias_effects.py (run with: pytest).

The plots are checked by reading the plotted points back from the matplotlib
figures and comparing them with values computed independently from the dataframe.
"""

import itertools

import matplotlib

# Use a non-interactive backend, so the tests work without a display.
matplotlib.use("Agg")

import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
import pytest  # noqa: E402
from matplotlib.colors import to_rgba  # noqa: E402
from PIL import Image  # noqa: E402

import plot_confirmation_bias_effects  # noqa: E402
from plot_confirmation_bias_effects import (  # noqa: E402
    INDIVIDUAL_POINTS_JITTER,
    MEAN_MARKER_SIZE,
    PARAMETERS,
    SERIES_OFFSET,
    SERIES_STYLES,
    STD_CONF_BIAS_COLUMN,
    STD_NO_CONF_BIAS_COLUMN,
    compute_group_means,
    compute_y_axis_limit,
    make_all_combined_plots,
    make_all_plots,
    make_combined_plot,
    plot_parameter_effect,
    select_dependent_variables,
)

NUM_AGENTS = (40, 100, 250)
AVG_CONNECTIONS = (2, 5, 10)
ACCEPTANCE = (0.2, 0.5, 0.8)
PARAMETER_VALUES = {
    "num-agents": NUM_AGENTS,
    "avg-connections": AVG_CONNECTIONS,
    "acceptance": ACCEPTANCE,
}
# The largest std in the test dataframe is 0.33, so the y axis limit is
# ceil(0.33 * 1.05 / 0.05) * 0.05 = 0.35.
EXPECTED_Y_AXIS_LIMIT = 0.35
# Literal expectations (not read from the module under test): the legend labels
# and the dataframe column that each of them describes.
LEGEND_LABELS = ["no confirmation bias", "confirmation bias"]
COLUMN_OF_LEGEND_LABEL = {
    "no confirmation bias": STD_NO_CONF_BIAS_COLUMN,
    "confirmation bias": STD_CONF_BIAS_COLUMN,
}


@pytest.fixture
def full_dataframe():
    """Creates data with one row per combination and all the values distinct.

    The std values are built from the positions of the parameter values, so that
    every parameter has a different, known influence on both series. Some of the
    influences are quadratic, so the values in a group are skewed and their mean
    differs from their median (a symmetric design would hide the use of a wrong
    statistic).
    """
    rows = []
    for (i, num_agents), (j, avg_connections), (k, acceptance) in itertools.product(
            enumerate(NUM_AGENTS), enumerate(AVG_CONNECTIONS), enumerate(ACCEPTANCE)
    ):
        rows.append(
            {
                "num-agents": num_agents,
                "avg-connections": avg_connections,
                "acceptance": acceptance,
                STD_NO_CONF_BIAS_COLUMN: 0.10 + 0.02 * i**2 + 0.02 * j + 0.01 * k**2,
                STD_CONF_BIAS_COLUMN: 0.12 + 0.025 * i**2 + 0.015 * j + 0.02 * k**2,
            }
        )
    return pd.DataFrame(rows)


@pytest.fixture
def captured_figures(monkeypatch):
    """Keeps the figures that the plotting functions create, so they can be inspected.

    The functions close the figure after saving it. The replacement of plt.close
    remembers the figure instead, and the figures are closed after the test.
    """
    figures = []
    real_close = plt.close
    monkeypatch.setattr(plot_confirmation_bias_effects.plt, "close", figures.append)
    yield figures
    # The patched plt.close is still active here, so the real one is used.
    for figure in figures:
        real_close(figure)


def expected_values(df, main_parameter, parameter_value, column):
    """Returns the sorted std values of one group, selected row by row."""
    return sorted(
        row[column] for _, row in df.iterrows() if row[main_parameter] == parameter_value
    )


def read_points(axes, dependent_variable="std"):
    """Reads the plotted points from the axes.

    Args:
        axes: The axes of a plot.
        dependent_variable: The variable shown in the plot; it gives the names of
            the dataframe columns of the series.

    Returns:
        A dictionary {(column, kind): array of (x, y) points}, where column is
        the dataframe column of the series (recognised by its colour) and kind is
        "mean" or "individual" (recognised by the size of the markers).
    """
    colors_to_columns = {
        tuple(np.round(to_rgba(SERIES_STYLES[suffix]["color"])[:3], 3)): (
            f"{dependent_variable}-{suffix}"
        )
        for suffix in ("no-conf-bias", "conf-bias")
    }
    points = {}
    for collection in axes.collections:
        kind = "mean" if collection.get_sizes()[0] == MEAN_MARKER_SIZE else "individual"
        column = colors_to_columns[tuple(np.round(collection.get_facecolor()[0][:3], 3))]
        points.setdefault((column, kind), []).append(np.asarray(collection.get_offsets()))
    return {key: np.vstack(value) for key, value in points.items()}


# ---------------------------------------------------------------------------
# Helper computations
# ---------------------------------------------------------------------------


@pytest.mark.parametrize("main_parameter", PARAMETERS)
def test_test_data_has_means_different_from_medians(full_dataframe, main_parameter):
    # A guard for the other tests: with such data a median would not pass for a mean.
    for parameter_value in PARAMETER_VALUES[main_parameter]:
        for column in (STD_NO_CONF_BIAS_COLUMN, STD_CONF_BIAS_COLUMN):
            values = expected_values(full_dataframe, main_parameter, parameter_value, column)
            assert abs(np.mean(values) - np.median(values)) > 0.003


@pytest.mark.parametrize("main_parameter", PARAMETERS)
def test_group_means_match_means_computed_row_by_row(full_dataframe, main_parameter):
    group_means = compute_group_means(full_dataframe, main_parameter)
    assert list(group_means.index) == list(PARAMETER_VALUES[main_parameter])
    for parameter_value in PARAMETER_VALUES[main_parameter]:
        for column in (STD_NO_CONF_BIAS_COLUMN, STD_CONF_BIAS_COLUMN):
            values = expected_values(full_dataframe, main_parameter, parameter_value, column)
            assert len(values) == 9
            assert group_means.loc[parameter_value, column] == pytest.approx(np.mean(values))


def test_y_axis_limit_is_rounded_up_above_the_largest_value(full_dataframe):
    assert compute_y_axis_limit(full_dataframe) == pytest.approx(EXPECTED_Y_AXIS_LIMIT)


def test_y_axis_limit_leaves_room_above_the_highest_point(full_dataframe):
    # The largest value can be in either of the columns.
    for column in (STD_NO_CONF_BIAS_COLUMN, STD_CONF_BIAS_COLUMN):
        df = full_dataframe.copy()
        df.loc[0, column] = 0.80
        limit = compute_y_axis_limit(df)
        assert limit > 0.80
        assert limit == pytest.approx(0.85)


# ---------------------------------------------------------------------------
# Content of a single plot
# ---------------------------------------------------------------------------


@pytest.mark.parametrize("main_parameter", PARAMETERS)
def test_plotted_points_match_the_data(
        full_dataframe, captured_figures, tmp_path, main_parameter
):
    plot_parameter_effect(full_dataframe, main_parameter, str(tmp_path / "plot.png"))
    (figure,) = captured_figures
    points = read_points(figure.axes[0])
    group_values = PARAMETER_VALUES[main_parameter]

    # Two series, each with the individual points and the means.
    assert set(points) == {
        (column, kind)
        for column in (STD_NO_CONF_BIAS_COLUMN, STD_CONF_BIAS_COLUMN)
        for kind in ("mean", "individual")
    }
    for series_index, column in enumerate((STD_NO_CONF_BIAS_COLUMN, STD_CONF_BIAS_COLUMN)):
        series_shift = SERIES_OFFSET * (-1 if series_index == 0 else 1)

        means = points[(column, "mean")]
        assert len(means) == len(group_values)
        for group_index, parameter_value in enumerate(group_values):
            values = expected_values(full_dataframe, main_parameter, parameter_value, column)
            # The mean marker is exactly at the centre of its series in the group.
            assert means[group_index, 0] == pytest.approx(group_index + series_shift)
            assert means[group_index, 1] == pytest.approx(np.mean(values))

        individual = points[(column, "individual")]
        assert len(individual) == 9 * len(group_values)
        for group_index, parameter_value in enumerate(group_values):
            in_group = np.abs(individual[:, 0] - (group_index + series_shift)) <= (
                    INDIVIDUAL_POINTS_JITTER + 1e-9
            )
            # Every individual value appears exactly once, in the right group.
            assert sorted(individual[in_group, 1]) == pytest.approx(
                expected_values(full_dataframe, main_parameter, parameter_value, column)
            )


def test_legend_entries_describe_the_data_drawn_in_their_colour(
        full_dataframe, captured_figures, tmp_path
):
    plot_parameter_effect(full_dataframe, "num-agents", str(tmp_path / "plot.png"))
    (figure,) = captured_figures
    (legend,) = figure.legends

    # Heights of the mean markers, grouped by the colour of the markers.
    means_by_color = {}
    for collection in figure.axes[0].collections:
        if collection.get_sizes()[0] == MEAN_MARKER_SIZE:
            color = tuple(np.round(collection.get_facecolor()[0][:3], 3))
            means_by_color.setdefault(color, []).extend(collection.get_offsets()[:, 1])

    for text, handle in zip(legend.get_texts(), legend.legend_handles):
        column = COLUMN_OF_LEGEND_LABEL[text.get_text()]
        color = tuple(np.round(handle.get_facecolor()[0][:3], 3))
        expected_means = [
            np.mean(expected_values(full_dataframe, "num-agents", value, column))
            for value in NUM_AGENTS
        ]
        assert means_by_color[color] == pytest.approx(expected_means)


def test_series_are_side_by_side_and_their_points_do_not_mix(
        full_dataframe, captured_figures, tmp_path
):
    plot_parameter_effect(full_dataframe, "acceptance", str(tmp_path / "plot.png"))
    (figure,) = captured_figures
    points = read_points(figure.axes[0])

    # Literal expectations, independent of the constants of the module: in every
    # group the series without the bias is on the left, the other one on the right.
    left_means = points[(STD_NO_CONF_BIAS_COLUMN, "mean")]
    right_means = points[(STD_CONF_BIAS_COLUMN, "mean")]
    for group_index, (left, right) in enumerate(zip(left_means, right_means)):
        assert left[0] < group_index < right[0]
        assert group_index - left[0] == pytest.approx(right[0] - group_index)

    # The rightmost point of the left series is to the left of the leftmost point
    # of the right series in the same group, so the individual points never mix.
    left_points = points[(STD_NO_CONF_BIAS_COLUMN, "individual")]
    right_points = points[(STD_CONF_BIAS_COLUMN, "individual")]
    for group_index in range(len(ACCEPTANCE)):
        left_group = left_points[np.round(left_points[:, 0]) == group_index]
        right_group = right_points[np.round(right_points[:, 0]) == group_index]
        assert left_group[:, 0].max() < right_group[:, 0].min()

    # Neighbouring groups do not overlap either.
    assert right_means[0][0] < left_means[1][0]
    assert right_means[1][0] < left_means[2][0]


def test_each_mean_lies_within_the_range_of_its_individual_points(
        full_dataframe, captured_figures, tmp_path
):
    plot_parameter_effect(full_dataframe, "acceptance", str(tmp_path / "plot.png"))
    (figure,) = captured_figures
    points = read_points(figure.axes[0])
    for column in (STD_NO_CONF_BIAS_COLUMN, STD_CONF_BIAS_COLUMN):
        for mean_x, mean_y in points[(column, "mean")]:
            nearby = points[(column, "individual")]
            nearby = nearby[np.abs(nearby[:, 0] - mean_x) <= INDIVIDUAL_POINTS_JITTER + 1e-9]
            assert nearby[:, 1].min() <= mean_y <= nearby[:, 1].max()


def test_axes_labels_ticks_and_legend(full_dataframe, captured_figures, tmp_path):
    plot_parameter_effect(full_dataframe, "num-agents", str(tmp_path / "plot.png"))
    (figure,) = captured_figures
    axes = figure.axes[0]
    assert axes.get_xlabel() == "num-agents"
    assert axes.get_ylabel() == "std"
    assert [label.get_text() for label in axes.get_xticklabels()] == ["40", "100", "250"]
    assert list(axes.get_xticks()) == [0, 1, 2]
    (legend,) = figure.legends
    assert [text.get_text() for text in legend.get_texts()] == LEGEND_LABELS


def test_tick_labels_of_float_parameter_are_short(
        full_dataframe, captured_figures, tmp_path
):
    plot_parameter_effect(full_dataframe, "acceptance", str(tmp_path / "plot.png"))
    (figure,) = captured_figures
    labels = [label.get_text() for label in figure.axes[0].get_xticklabels()]
    assert labels == ["0.2", "0.5", "0.8"]


def test_y_axis_starts_at_zero(full_dataframe, captured_figures, tmp_path):
    plot_parameter_effect(full_dataframe, "acceptance", str(tmp_path / "plot.png"))
    (figure,) = captured_figures
    assert figure.axes[0].get_ylim() == pytest.approx((0.0, EXPECTED_Y_AXIS_LIMIT))


def test_means_are_not_connected_by_lines(full_dataframe, captured_figures, tmp_path):
    plot_parameter_effect(full_dataframe, "acceptance", str(tmp_path / "plot.png"))
    (figure,) = captured_figures
    assert len(figure.axes[0].lines) == 0


def test_series_differ_in_colour_and_marker_shape(
        full_dataframe, captured_figures, tmp_path
):
    plot_parameter_effect(full_dataframe, "acceptance", str(tmp_path / "plot.png"))
    (figure,) = captured_figures
    collections = figure.axes[0].collections
    colors = {tuple(np.round(c.get_facecolor()[0][:3], 3)) for c in collections}
    shapes = {len(c.get_paths()[0].vertices) for c in collections}
    assert len(colors) == 2
    # Together with the colours, the shapes keep the series apart in grayscale.
    assert len(shapes) == 2


def test_plot_does_not_modify_the_dataframe(full_dataframe, tmp_path):
    original = full_dataframe.copy()
    plot_parameter_effect(full_dataframe, "acceptance", str(tmp_path / "plot.png"))
    pd.testing.assert_frame_equal(full_dataframe, original)


def test_plot_is_reproducible(full_dataframe, captured_figures, tmp_path):
    plot_parameter_effect(full_dataframe, "acceptance", str(tmp_path / "a.png"))
    plot_parameter_effect(full_dataframe, "acceptance", str(tmp_path / "b.png"))
    first, second = (read_points(figure.axes[0]) for figure in captured_figures)
    for key in first:
        np.testing.assert_array_equal(first[key], second[key])
    assert (tmp_path / "a.png").read_bytes() == (tmp_path / "b.png").read_bytes()


# ---------------------------------------------------------------------------
# Comparability of the three plots
# ---------------------------------------------------------------------------


def test_make_all_plots_writes_one_file_per_parameter(full_dataframe, tmp_path):
    paths = make_all_plots(full_dataframe, str(tmp_path))
    assert [path.split("/")[-1] for path in paths] == [
        f"plot_{parameter}.png" for parameter in PARAMETERS
    ]
    for path in paths:
        with open(path, "rb") as file:
            assert file.read(8) == b"\x89PNG\r\n\x1a\n"


def test_make_all_plots_supports_vector_formats(full_dataframe, tmp_path):
    paths = make_all_plots(full_dataframe, str(tmp_path), extension="pdf")
    for path in paths:
        with open(path, "rb") as file:
            assert file.read(5) == b"%PDF-"


def test_separate_plots_share_the_y_axis_and_layout(
        full_dataframe, captured_figures, tmp_path
):
    make_all_plots(full_dataframe, str(tmp_path))
    assert len(captured_figures) == 3

    limits = [figure.axes[0].get_ylim() for figure in captured_figures]
    assert limits[0] == pytest.approx((0.0, EXPECTED_Y_AXIS_LIMIT))
    assert limits[0] == limits[1] == limits[2]

    sizes = [tuple(figure.get_size_inches()) for figure in captured_figures]
    positions = [tuple(figure.axes[0].get_position().bounds) for figure in captured_figures]
    assert sizes[0] == sizes[1] == sizes[2]
    assert positions[0] == pytest.approx(positions[1])
    assert positions[0] == pytest.approx(positions[2])


def test_separate_plot_files_have_exactly_the_nominal_size(full_dataframe, tmp_path):
    # The images are not cropped, so the axes are in the same place in every file.
    dpi = 300
    paths = make_all_plots(full_dataframe, str(tmp_path), dpi=dpi)
    width, height = plot_confirmation_bias_effects.SINGLE_PLOT_SIZE
    for path in paths:
        assert Image.open(path).size == (round(width * dpi), round(height * dpi))


def test_combined_file_has_exactly_the_nominal_size(full_dataframe, tmp_path):
    dpi = 300
    output_path = tmp_path / "combined.png"
    make_combined_plot(full_dataframe, str(output_path), dpi=dpi)
    width, height = plot_confirmation_bias_effects.COMBINED_PLOT_SIZE
    assert Image.open(output_path).size == (round(width * dpi), round(height * dpi))


def test_y_axis_limit_covers_all_values_even_if_only_one_plot_has_them(
        full_dataframe, captured_figures, tmp_path
):
    # A single large value must raise the limit of every plot, not only of the
    # plot in which its group has the highest mean.
    df = full_dataframe.copy()
    df.loc[0, STD_CONF_BIAS_COLUMN] = 0.95
    make_all_plots(df, str(tmp_path))
    limits = [figure.axes[0].get_ylim()[1] for figure in captured_figures]
    assert limits == pytest.approx([1.0, 1.0, 1.0])


# ---------------------------------------------------------------------------
# Combined figure
# ---------------------------------------------------------------------------


def test_combined_figure_has_three_panels_with_the_same_data_as_single_plots(
        full_dataframe, captured_figures, tmp_path
):
    # The single plots are created first, so they are the first three captured figures.
    make_all_plots(full_dataframe, str(tmp_path))
    combined_figure = make_combined_plot(full_dataframe, str(tmp_path / "combined.png"))
    single_figures = captured_figures[:3]

    assert len(combined_figure.axes) == 3
    for panel, single_figure, main_parameter in zip(
            combined_figure.axes, single_figures, PARAMETERS
    ):
        assert panel.get_xlabel() == main_parameter
        panel_points = read_points(panel)
        single_points = read_points(single_figure.axes[0])
        assert set(panel_points) == set(single_points)
        for key in single_points:
            np.testing.assert_allclose(panel_points[key], single_points[key])


def test_combined_figure_shares_one_y_axis_and_one_legend(full_dataframe, tmp_path):
    figure = make_combined_plot(full_dataframe, str(tmp_path / "combined.png"))
    first, second, third = figure.axes

    for axes in (first, second, third):
        assert axes.get_ylim() == pytest.approx((0.0, EXPECTED_Y_AXIS_LIMIT))
    assert first.get_shared_y_axes().joined(first, second)
    assert first.get_shared_y_axes().joined(first, third)

    # The y axis is labelled only once, on the left.
    assert first.get_ylabel() == "std"
    assert second.get_ylabel() == third.get_ylabel() == ""

    # There is a single legend for the whole figure.
    assert [axes.get_legend() for axes in figure.axes] == [None, None, None]
    (legend,) = figure.legends
    assert [text.get_text() for text in legend.get_texts()] == LEGEND_LABELS


def test_combined_figure_is_written_to_the_requested_file(full_dataframe, tmp_path):
    output_path = tmp_path / "combined.pdf"
    make_combined_plot(full_dataframe, str(output_path))
    assert output_path.read_bytes()[:5] == b"%PDF-"


# ---------------------------------------------------------------------------
# Whole pipeline on the demo data
# ---------------------------------------------------------------------------


def test_demo_dataframe_has_one_row_per_combination():
    df = plot_confirmation_bias_effects.make_demo_dataframe()
    assert len(df) == 27
    assert not df.duplicated(subset=PARAMETERS).any()
    assert (df[[STD_NO_CONF_BIAS_COLUMN, STD_CONF_BIAS_COLUMN]] > 0).all().all()


def test_whole_pipeline_runs_on_demo_data(tmp_path):
    df = plot_confirmation_bias_effects.make_demo_dataframe()
    paths = make_all_plots(df, str(tmp_path))
    combined_paths = make_all_combined_plots(df, str(tmp_path))
    # Three plots and one combined figure for each of the two dependent variables.
    assert len(paths) == 6
    assert len(combined_paths) == 2
    assert len(list(tmp_path.rglob("*.png"))) == 8


# ---------------------------------------------------------------------------
# The second dependent variable: share-extremes
# ---------------------------------------------------------------------------

SHARE_NO_BIAS_COLUMN = "share-extremes-no-conf-bias"
SHARE_BIAS_COLUMN = "share-extremes-conf-bias"
# The largest share is 0.17, so the limit of the y axis of the share plots is
# ceil(0.17 * 1.05 / 0.05) * 0.05 = 0.20. It differs from the limit of std (0.35).
EXPECTED_SHARE_Y_AXIS_LIMIT = 0.20


@pytest.fixture
def dataframe_with_shares(full_dataframe):
    """Adds the share-extremes columns, with values that differ from the std ones.

    The share without the confirmation bias is exactly zero for one combination of
    the parameters, because the share of extreme values can be zero.
    """
    df = full_dataframe.copy()
    positions = {
        "num-agents": {value: index for index, value in enumerate(NUM_AGENTS)},
        "avg-connections": {value: index for index, value in enumerate(AVG_CONNECTIONS)},
        "acceptance": {value: index for index, value in enumerate(ACCEPTANCE)},
    }
    i = df["num-agents"].map(positions["num-agents"])
    j = df["avg-connections"].map(positions["avg-connections"])
    k = df["acceptance"].map(positions["acceptance"])
    df[SHARE_NO_BIAS_COLUMN] = 0.02 * i**2 + 0.01 * j + 0.005 * k**2
    df[SHARE_BIAS_COLUMN] = 0.01 + 0.025 * i**2 + 0.01 * j + 0.01 * k**2
    return df


def test_share_data_has_a_zero_and_a_different_scale_than_std(dataframe_with_shares):
    assert dataframe_with_shares[SHARE_NO_BIAS_COLUMN].min() == 0
    assert dataframe_with_shares[SHARE_BIAS_COLUMN].max() == pytest.approx(0.17)
    assert dataframe_with_shares[STD_CONF_BIAS_COLUMN].max() == pytest.approx(0.33)


def test_y_axis_limit_is_computed_for_each_variable_separately(dataframe_with_shares):
    assert compute_y_axis_limit(dataframe_with_shares, "std") == pytest.approx(0.35)
    assert compute_y_axis_limit(
        dataframe_with_shares, "share-extremes"
    ) == pytest.approx(EXPECTED_SHARE_Y_AXIS_LIMIT)


@pytest.mark.parametrize("main_parameter", PARAMETERS)
def test_group_means_of_share_extremes_match_means_computed_row_by_row(
        dataframe_with_shares, main_parameter
):
    group_means = compute_group_means(dataframe_with_shares, main_parameter, "share-extremes")
    assert list(group_means.columns) == [SHARE_NO_BIAS_COLUMN, SHARE_BIAS_COLUMN]
    for parameter_value in PARAMETER_VALUES[main_parameter]:
        for column in (SHARE_NO_BIAS_COLUMN, SHARE_BIAS_COLUMN):
            values = expected_values(
                dataframe_with_shares, main_parameter, parameter_value, column
            )
            assert group_means.loc[parameter_value, column] == pytest.approx(np.mean(values))


@pytest.mark.parametrize("main_parameter", PARAMETERS)
def test_plotted_share_points_match_the_data(
        dataframe_with_shares, captured_figures, tmp_path, main_parameter
):
    plot_parameter_effect(
        dataframe_with_shares,
        main_parameter,
        str(tmp_path / "plot.png"),
        dependent_variable="share-extremes",
    )
    (figure,) = captured_figures
    axes = figure.axes[0]
    points = read_points(axes, "share-extremes")
    group_values = PARAMETER_VALUES[main_parameter]

    assert axes.get_ylabel() == "share-extremes"
    assert axes.get_ylim() == pytest.approx((0.0, EXPECTED_SHARE_Y_AXIS_LIMIT))
    for series_index, column in enumerate((SHARE_NO_BIAS_COLUMN, SHARE_BIAS_COLUMN)):
        series_shift = 0.17 * (-1 if series_index == 0 else 1)
        means = points[(column, "mean")]
        individual = points[(column, "individual")]
        assert len(individual) == 9 * len(group_values)
        for group_index, parameter_value in enumerate(group_values):
            values = expected_values(dataframe_with_shares, main_parameter, parameter_value, column)
            assert means[group_index, 0] == pytest.approx(group_index + series_shift)
            assert means[group_index, 1] == pytest.approx(np.mean(values))
            in_group = np.abs(individual[:, 0] - (group_index + series_shift)) <= 0.061
            assert sorted(individual[in_group, 1]) == pytest.approx(values)


def test_plot_confirmation_bias_effects_do_not_change_when_share_columns_are_present(
        full_dataframe, dataframe_with_shares, captured_figures, tmp_path
):
    plot_parameter_effect(full_dataframe, "acceptance", str(tmp_path / "a.png"))
    plot_parameter_effect(dataframe_with_shares, "acceptance", str(tmp_path / "b.png"))
    std_only, with_shares = (figure.axes[0] for figure in captured_figures)
    assert with_shares.get_ylabel() == "std"
    assert with_shares.get_ylim() == pytest.approx(std_only.get_ylim())
    first, second = read_points(std_only), read_points(with_shares)
    for key in first:
        np.testing.assert_array_equal(first[key], second[key])
    assert (tmp_path / "a.png").read_bytes() == (tmp_path / "b.png").read_bytes()


def test_make_all_plots_creates_a_subfolder_for_each_variable(
        dataframe_with_shares, tmp_path
):
    output_dir = tmp_path / "does" / "not" / "exist"
    paths = make_all_plots(dataframe_with_shares, str(output_dir))
    expected = [
        str(output_dir / variable / f"plot_{parameter}.png")
        for variable in ("std", "share-extremes")
        for parameter in PARAMETERS
    ]
    assert paths == expected
    for path in paths:
        with open(path, "rb") as file:
            assert file.read(8) == b"\x89PNG\r\n\x1a\n"


def test_plots_of_each_variable_have_their_own_shared_y_axis(
        dataframe_with_shares, captured_figures, tmp_path
):
    make_all_plots(dataframe_with_shares, str(tmp_path))
    std_figures, share_figures = captured_figures[:3], captured_figures[3:]
    assert len(share_figures) == 3
    std_limits = [figure.axes[0].get_ylim()[1] for figure in std_figures]
    share_limits = [figure.axes[0].get_ylim()[1] for figure in share_figures]
    assert std_limits == pytest.approx([0.35] * 3)
    assert share_limits == pytest.approx([EXPECTED_SHARE_Y_AXIS_LIMIT] * 3)
    # All six plots have the same size and layout, so they can be put together.
    positions = {tuple(np.round(f.axes[0].get_position().bounds, 6)) for f in captured_figures}
    sizes = {tuple(f.get_size_inches()) for f in captured_figures}
    assert len(positions) == 1 and len(sizes) == 1


def test_dependent_variables_argument_selects_the_series(
        dataframe_with_shares, tmp_path
):
    paths = make_all_plots(
        dataframe_with_shares, str(tmp_path), dependent_variables=["share-extremes"]
    )
    assert len(paths) == 3
    assert all("/share-extremes/" in path for path in paths)
    assert not (tmp_path / "std").exists()


def test_dataframe_without_share_columns_gives_only_plot_confirmation_bias_effects(full_dataframe, tmp_path):
    paths = make_all_plots(full_dataframe, str(tmp_path))
    assert len(paths) == 3
    assert all("/std/" in path for path in paths)


def test_selecting_variables_validates_the_request(full_dataframe, dataframe_with_shares):
    assert select_dependent_variables(dataframe_with_shares) == ["std", "share-extremes"]
    assert select_dependent_variables(full_dataframe) == ["std"]
    with pytest.raises(ValueError, match="Unknown dependent variable 'mean'"):
        select_dependent_variables(full_dataframe, ["mean"])
    with pytest.raises(ValueError, match="share-extremes-conf-bias"):
        select_dependent_variables(full_dataframe, ["share-extremes"])
    with pytest.raises(ValueError, match="no columns of any"):
        select_dependent_variables(full_dataframe[PARAMETERS])


def test_a_share_column_missing_one_series_is_not_used_by_default(dataframe_with_shares):
    incomplete = dataframe_with_shares.drop(columns=[SHARE_BIAS_COLUMN])
    assert select_dependent_variables(incomplete) == ["std"]
    with pytest.raises(ValueError, match=SHARE_BIAS_COLUMN):
        select_dependent_variables(incomplete, ["share-extremes"])


def test_combined_figures_are_created_for_each_variable(dataframe_with_shares, tmp_path):
    paths = make_all_combined_plots(dataframe_with_shares, str(tmp_path))
    assert paths == [
        str(tmp_path / "std" / "plot_combined.png"),
        str(tmp_path / "share-extremes" / "plot_combined.png"),
    ]
    figure = make_combined_plot(
        dataframe_with_shares, str(tmp_path / "c.png"), dependent_variable="share-extremes"
    )
    assert figure.axes[0].get_ylabel() == "share-extremes"
    for panel, main_parameter in zip(figure.axes, PARAMETERS):
        assert panel.get_ylim() == pytest.approx((0.0, EXPECTED_SHARE_Y_AXIS_LIMIT))
        points = read_points(panel, "share-extremes")
        for column in (SHARE_NO_BIAS_COLUMN, SHARE_BIAS_COLUMN):
            expected_means = [
                np.mean(expected_values(dataframe_with_shares, main_parameter, value, column))
                for value in PARAMETER_VALUES[main_parameter]
            ]
            assert points[(column, "mean")][:, 1] == pytest.approx(expected_means)