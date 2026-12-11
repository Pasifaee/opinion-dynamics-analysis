"""Generate a box plot comparing the distributions of the two measures of polarization.

The plot has one box for each measure of polarization: 'std' and 'share-extremes'
(see DEPENDENT_VARIABLES in std_plots.py). It shows how the distribution of the values
differs when another measure is applied to the same data.

The input dataframe is the raw data, before any grouping by the combinations of the
parameters: each row is one observation (for example one simulation run) and the
columns 'std' and 'share-extremes' contain the values of the two measures for it. The
other columns (the parameters, confirmation-bias?, ...) are ignored. The box of a
measure summarises all its values in the dataframe, regardless of the parameters.

Both measures take values between 0 and 1, so they are drawn on one shared y axis.
The range of the axis is the whole range of the values with a small margin on both
sides, so that the values equal to 0 or 1 (the edges of the boxes, the whiskers and
the outliers) are fully visible and not cut by the edge of the plot.

The plot has the same size and style as the plots of std_plots.py. It is saved in the
output directory of that script, next to the subfolders of the dependent variables.
"""

import itertools
import sys
from pathlib import Path
from typing import List, Optional, Tuple

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.ticker import MultipleLocator

from plot_confirmation_bias_effects import (
    DEPENDENT_VARIABLES,
    GRID_COLOR,
    PLOT_STYLE,
    SINGLE_PLOT_SIZE,
    TEXT_COLOR,
)

# The range of the values of the measures of polarization (both are fractions).
VALUE_RANGE = (0.0, 1.0)
# The margin above and below the range of the values, as a fraction of the range.
Y_AXIS_MARGIN = 0.05
Y_AXIS_TICK_STEP = 0.2

# The boxes are grey, because their colour carries no meaning: the colours of the other
# plots (blue and orange) mean the model without and with the confirmation bias.
BOX_COLOR = "#bdbdbd"
BOX_WIDTH = 0.5
BOX_LINE_WIDTH = 0.8
MEDIAN_LINE_WIDTH = 1.6
OUTLIER_MARKER_SIZE = 4
# The outliers are translucent, so that the places where there are many of them (for
# example the values equal to 0 or 1) are darker.
OUTLIER_ALPHA = 0.5

# Fixed positions of the axes (as fractions of the figure), as in std_plots.py.
BOX_PLOT_MARGINS = {"left": 0.19, "right": 0.97, "bottom": 0.11, "top": 0.97}


def compute_y_axis_limits(values: np.ndarray) -> Tuple[float, float]:
    """Computes the limits of the y axis, with a margin around the range of the values.

    The limits always cover the whole range of the values of the measures
    (VALUE_RANGE), even if the data do not reach its ends, so the plots made from
    different data are comparable. If some values are outside this range, the limits
    are extended to include them, so that no value is ever cut off.

    Args:
        values: All the values that are drawn.

    Returns:
        A tuple (lower limit, upper limit).
    """
    lowest_value = min(VALUE_RANGE[0], float(values.min()))
    highest_value = max(VALUE_RANGE[1], float(values.max()))
    margin = Y_AXIS_MARGIN * (highest_value - lowest_value)
    return lowest_value - margin, highest_value + margin


def plot_boxplots(
        df: pd.DataFrame,
        output_path: str,
        dependent_variables: Optional[List[str]] = None,
        dpi: int = 300,
) -> None:
    """Draws a box plot of every measure of polarization side by side and saves it.

    The plot shows the distributions of the measures on a common y axis. The box
    covers the values between the first and the third quartile, the line inside
    it is the median, the whiskers reach the furthest values within 1.5 of the
    interquartile range from the box, and the points are the outliers.

    Args:
        df: Raw dataframe, with one row per observation and a column for each
            measure of polarization (see the module docstring). The missing values
            are ignored.
        output_path: Path of the file to be written. The format (for example PNG,
            PDF or SVG) is determined by the extension; PDF and SVG are vector
            formats, which are the best choice for a paper.
        dependent_variables: Names of the columns with the measures to be drawn. By
            default, all of DEPENDENT_VARIABLES ('std' and 'share-extremes').
        dpi: Resolution of the saved image (relevant for raster formats only).

    Raises:
        ValueError: If the dataframe has no column of a requested measure.
    """
    if dependent_variables is None:
        dependent_variables = DEPENDENT_VARIABLES
    missing_columns = [
        variable for variable in dependent_variables if variable not in df.columns
    ]
    if missing_columns:
        raise ValueError(f"The dataframe has no columns {missing_columns}.")

    values_of_variables = [df[variable].dropna() for variable in dependent_variables]
    lower_limit, upper_limit = compute_y_axis_limits(
        np.concatenate([values.to_numpy() for values in values_of_variables])
    )

    with plt.rc_context(PLOT_STYLE):
        figure, axes = plt.subplots(figsize=SINGLE_PLOT_SIZE)
        figure.subplots_adjust(**BOX_PLOT_MARGINS)
        axes.boxplot(
            values_of_variables,
            tick_labels=dependent_variables,
            whis=(0,100),
            widths=BOX_WIDTH,
            patch_artist=True,
            boxprops={
                "facecolor": BOX_COLOR,
                "edgecolor": TEXT_COLOR,
                "linewidth": BOX_LINE_WIDTH,
            },
            medianprops={"color": TEXT_COLOR, "linewidth": MEDIAN_LINE_WIDTH},
            whiskerprops={"color": TEXT_COLOR, "linewidth": BOX_LINE_WIDTH},
            capprops={"color": TEXT_COLOR, "linewidth": BOX_LINE_WIDTH},
            flierprops={
                "marker": "o",
                "markersize": OUTLIER_MARKER_SIZE,
                "markerfacecolor": BOX_COLOR,
                "markeredgecolor": TEXT_COLOR,
                "markeredgewidth": BOX_LINE_WIDTH,
                "alpha": OUTLIER_ALPHA,
            },
        )

        axes.spines[["top", "right"]].set_visible(False)
        axes.yaxis.grid(True, color=GRID_COLOR, linewidth=0.6)
        # The grid is drawn below the boxes.
        axes.set_axisbelow(True)
        axes.tick_params(axis="x", length=0)
        axes.set_ylim(lower_limit, upper_limit)
        # The ticks are at the multiples of the step, so there are no ticks in the
        # margins and the ends of the range of the values (0 and 1) are labelled.
        axes.yaxis.set_major_locator(MultipleLocator(Y_AXIS_TICK_STEP))
        axes.set_ylabel("value")

        # The figure is saved without cropping, so that the axes have the same size
        # and position as in the other plots.
        figure.savefig(output_path, dpi=dpi)
        plt.close(figure)


def make_boxplot(
        df: pd.DataFrame, output_dir: str = ".", extension: str = "png", **kwargs
) -> str:
    """Creates the box plot and saves it in the output directory.

    Use the same output directory as for make_all_plots in std_plots.py: the plot
    is saved there, next to the subfolders of the dependent variables.

    Args:
        df: Raw dataframe, with one row per observation and a column for each
            measure of polarization (see the module docstring).
        output_dir: Directory in which the file is saved (created if it does not
            exist).
        extension: File extension, which selects the format ("png", "pdf", "svg").
        **kwargs: Additional arguments passed to plot_boxplots.

    Returns:
        Path of the created file.
    """
    Path(output_dir).mkdir(parents=True, exist_ok=True)
    output_path = str(Path(output_dir) / f"plot_boxplots.{extension}")
    plot_boxplots(df, output_path, **kwargs)
    return output_path


def make_demo_dataframe() -> pd.DataFrame:
    """Creates a synthetic raw dataframe for trying out the script.

    Returns:
        Dataframe with one row for each of 20 runs for every combination of the
        parameters and of the confirmation bias. The values of std and
        share-extremes are between 0 and 1, and some of them are exactly 0 or 1.
    """
    random_generator = np.random.default_rng(0)
    runs_per_combination = 20
    rows = []
    for num_agents, avg_connections, acceptance, bias in itertools.product(
            (40, 100, 250), (2, 5, 10), (0.2, 0.5, 0.8), (False, True)
    ):
        std_center = 0.3 + 0.4 * acceptance + (0.1 if bias else 0.0)
        share_center = 0.05 + 0.4 * acceptance + (0.15 if bias else 0.0)
        for _ in range(runs_per_combination):
            rows.append(
                {
                    "num-agents": num_agents,
                    "avg-connections": avg_connections,
                    "acceptance": acceptance,
                    "confirmation-bias?": bias,
                    "std": np.clip(random_generator.normal(std_center, 0.25), 0, 1),
                    "share-extremes": np.clip(
                        random_generator.normal(share_center, 0.3), 0, 1
                    ),
                }
            )
    return pd.DataFrame(rows)


if __name__ == "__main__":
    # Replace the demo dataframe with your own data when using the script.
    demo_output_dir = sys.argv[1] if len(sys.argv) > 1 else "."
    print(make_boxplot(make_demo_dataframe(), demo_output_dir))