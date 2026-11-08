"""Generate plots of how the model parameters affect the standard deviation (std).

For each main parameter in PARAMETERS one plot is produced. The data is grouped by
the values of the main parameter. For each value, and separately for the model with
and without the confirmation bias, the plot shows:

    * small translucent points: the individual std values, one for every
      combination of the two remaining parameters,
    * a large marker: the mean of these values.

The three plots are meant to be placed next to each other in a paper, so they all
use the same y axis range (starting at zero) and exactly the same layout, which
makes the heights of the points comparable between the plots. The plots can be
saved either as three separate files (make_all_plots) or as one figure with three
panels that share the y axis (make_combined_plot).

The input dataframe is expected to be in the "wide" form, with the columns:
'num-agents', 'avg-connections', 'acceptance', 'std-conf-bias' and
'std-no-conf-bias'.
"""

import itertools
from typing import List, Optional

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.axes import Axes
from matplotlib.figure import Figure

PARAMETERS = ["num-agents", "avg-connections", "acceptance"]
STD_CONF_BIAS_COLUMN = "std-conf-bias"
STD_NO_CONF_BIAS_COLUMN = "std-no-conf-bias"

# The colours are colour-blind safe. The marker shapes differ as well, so that the
# series can be told apart in a grayscale print.
SERIES_STYLES = {
    STD_NO_CONF_BIAS_COLUMN: {
        "label": "no confirmation bias",
        "color": "#2a78d6",
        "marker": "o",
    },
    STD_CONF_BIAS_COLUMN: {
        "label": "confirmation bias",
        "color": "#eb6834",
        "marker": "s",
    },
}

# Horizontal distance of each series from the centre of a group (in x units, where
# the distance between neighbouring groups is 1).
SERIES_OFFSET = 0.17
# Maximal horizontal shift of the individual points, which prevents overlapping.
INDIVIDUAL_POINTS_JITTER = 0.06
INDIVIDUAL_POINT_SIZE = 12
MEAN_MARKER_SIZE = 60
INDIVIDUAL_POINT_ALPHA = 0.4
TEXT_COLOR = "#222222"
GRID_COLOR = "#d9d9d9"
# The y axis limit is rounded up to a multiple of this value.
Y_AXIS_ROUNDING_STEP = 0.05

# Size of a single plot and of the combined figure (in inches).
SINGLE_PLOT_SIZE = (3.4, 3.0)
COMBINED_PLOT_SIZE = (7.0, 2.9)
# Fixed positions of the axes (as fractions of the figure). They are not computed
# automatically, so that the axes of all the saved plots have exactly the same size.
SINGLE_PLOT_MARGINS = {"left": 0.19, "right": 0.97, "bottom": 0.17, "top": 0.84}
COMBINED_PLOT_MARGINS = {
    "left": 0.075, "right": 0.99, "bottom": 0.18, "top": 0.86, "wspace": 0.06,
}

PLOT_STYLE = {
    "font.size": 9,
    "axes.labelsize": 9,
    "xtick.labelsize": 8.5,
    "ytick.labelsize": 8.5,
    "legend.fontsize": 8.5,
    "text.color": TEXT_COLOR,
    "axes.labelcolor": TEXT_COLOR,
    # Embed fonts as TrueType in PDF and PS files, as required by many publishers.
    "pdf.fonttype": 42,
    "ps.fonttype": 42,
}


def compute_group_means(df: pd.DataFrame, main_parameter: str) -> pd.DataFrame:
    """Computes the mean std for each value of the main parameter.

    Args:
        df: Dataframe in the wide form (see the module docstring).
        main_parameter: Name of the column by which the data is grouped.

    Returns:
        Dataframe indexed by the sorted values of the main parameter, with one
        column for the mean std with the confirmation bias and one for the mean
        std without it.
    """
    return df.groupby(main_parameter)[
        [STD_NO_CONF_BIAS_COLUMN, STD_CONF_BIAS_COLUMN]
    ].mean()


def compute_y_axis_limit(df: pd.DataFrame) -> float:
    """Computes the upper limit of the y axis shared by all the plots.

    The limit is based on the largest std value in the whole dataframe, so it is the
    same for every main parameter. It leaves a small margin above the highest point.

    Args:
        df: Dataframe in the wide form (see the module docstring).

    Returns:
        The upper limit of the y axis.
    """
    largest_value = df[[STD_NO_CONF_BIAS_COLUMN, STD_CONF_BIAS_COLUMN]].to_numpy().max()
    return np.ceil(largest_value * 1.05 / Y_AXIS_ROUNDING_STEP) * Y_AXIS_ROUNDING_STEP


def draw_parameter_effect(
    axes: Axes,
    df: pd.DataFrame,
    main_parameter: str,
    y_axis_limit: float,
) -> None:
    """Draws the points of std for one main parameter on the given axes.

    Args:
        axes: Matplotlib axes on which the points are drawn.
        df: Dataframe in the wide form (see the module docstring).
        main_parameter: Parameter whose influence on std is shown on the x axis.
        y_axis_limit: Upper limit of the y axis. The lower limit is always zero.
    """
    group_means = compute_group_means(df, main_parameter)
    # A fixed seed makes the horizontal shifts of the points reproducible.
    random_generator = np.random.default_rng(0)

    for series_index, (column, style) in enumerate(SERIES_STYLES.items()):
        # The series are placed symmetrically around the centre of the group.
        series_shift = (series_index - (len(SERIES_STYLES) - 1) / 2) * 2 * SERIES_OFFSET
        for group_index, parameter_value in enumerate(group_means.index):
            group_center = group_index + series_shift
            individual_values = df.loc[df[main_parameter] == parameter_value, column]
            shifts = random_generator.uniform(
                -INDIVIDUAL_POINTS_JITTER,
                INDIVIDUAL_POINTS_JITTER,
                size=len(individual_values),
            )
            axes.scatter(
                group_center + shifts,
                individual_values,
                s=INDIVIDUAL_POINT_SIZE,
                marker=style["marker"],
                color=style["color"],
                alpha=INDIVIDUAL_POINT_ALPHA,
                linewidths=0,
                zorder=2,
            )
            mean_value = group_means.loc[parameter_value, column]
            axes.scatter(
                group_center,
                mean_value,
                s=MEAN_MARKER_SIZE,
                marker=style["marker"],
                color=style["color"],
                edgecolor=TEXT_COLOR,
                linewidths=0.8,
                zorder=3,
                # Only the first group adds the series to the legend.
                label=style["label"] if group_index == 0 else None,
            )

    axes.spines[["top", "right"]].set_visible(False)
    axes.yaxis.grid(True, color=GRID_COLOR, linewidth=0.6)
    # The grid is drawn below the points.
    axes.set_axisbelow(True)
    axes.tick_params(axis="x", length=0)
    axes.set_xticks(range(len(group_means)))
    axes.set_xticklabels([f"{value:g}" for value in group_means.index])
    axes.set_xlim(-0.5, len(group_means) - 0.5)
    axes.set_ylim(0, y_axis_limit)
    axes.set_xlabel(main_parameter)


def plot_parameter_effect(
    df: pd.DataFrame,
    main_parameter: str,
    output_path: str,
    y_axis_limit: Optional[float] = None,
    dpi: int = 300,
) -> None:
    """Creates a plot of std for one main parameter and saves it to a file.

    Args:
        df: Dataframe in the wide form (see the module docstring).
        main_parameter: Parameter whose influence on std is shown on the x axis.
        output_path: Path of the file to be written. The format (for example PNG,
            PDF or SVG) is determined by the extension; PDF and SVG are vector
            formats, which are the best choice for a paper.
        y_axis_limit: Upper limit of the y axis. If it is not given, it is computed
            from the data. Pass the same value to every plot that is placed next to
            another one (make_all_plots does it automatically).
        dpi: Resolution of the saved image (relevant for raster formats only).
    """
    if y_axis_limit is None:
        y_axis_limit = compute_y_axis_limit(df)

    with plt.rc_context(PLOT_STYLE):
        figure, axes = plt.subplots(figsize=SINGLE_PLOT_SIZE)
        figure.subplots_adjust(**SINGLE_PLOT_MARGINS)
        draw_parameter_effect(axes, df, main_parameter, y_axis_limit)
        axes.set_ylabel("std")
        # The legend is centred on the figure, not on the axes, which are shifted
        # to the right by the y axis labels.
        figure.legend(
            frameon=False,
            loc="upper center",
            bbox_to_anchor=(0.5, 1.0),
            ncol=len(SERIES_STYLES),
            handletextpad=0.2,
            columnspacing=1.0,
        )
        # The figure is saved without cropping, so that the axes of all the plots
        # keep exactly the same size and position.
        figure.savefig(output_path, dpi=dpi)
        plt.close(figure)


def make_all_plots(
    df: pd.DataFrame, output_dir: str = ".", extension: str = "png", **kwargs
) -> List[str]:
    """Creates a separate file with a plot for each of the main parameters.

    All the plots have the same size, layout and y axis range.

    Args:
        df: Dataframe in the wide form (see the module docstring).
        output_dir: Directory in which the files are saved.
        extension: File extension, which selects the format ("png", "pdf", "svg").
        **kwargs: Additional arguments passed to plot_parameter_effect.

    Returns:
        Paths of the created files.
    """
    y_axis_limit = compute_y_axis_limit(df)
    output_paths = []
    for main_parameter in PARAMETERS:
        output_path = f"{output_dir}/plot_{main_parameter}.{extension}"
        plot_parameter_effect(
            df, main_parameter, output_path, y_axis_limit=y_axis_limit, **kwargs
        )
        output_paths.append(output_path)
    return output_paths


def make_combined_plot(
    df: pd.DataFrame, output_path: str, dpi: int = 300
) -> Figure:
    """Creates one figure with a panel for each main parameter and saves it.

    The panels are placed next to each other and share the y axis, so the y axis
    is labelled only once and there is a single legend for all of them.

    Args:
        df: Dataframe in the wide form (see the module docstring).
        output_path: Path of the file to be written (the extension selects the
            format, for example PNG, PDF or SVG).
        dpi: Resolution of the saved image (relevant for raster formats only).

    Returns:
        The saved (already closed) figure.
    """
    y_axis_limit = compute_y_axis_limit(df)
    with plt.rc_context(PLOT_STYLE):
        figure, all_axes = plt.subplots(
            1, len(PARAMETERS), figsize=COMBINED_PLOT_SIZE, sharey=True
        )
        figure.subplots_adjust(**COMBINED_PLOT_MARGINS)
        for axes, main_parameter in zip(all_axes, PARAMETERS):
            draw_parameter_effect(axes, df, main_parameter, y_axis_limit)
        all_axes[0].set_ylabel("std")

        handles, labels = all_axes[0].get_legend_handles_labels()
        figure.legend(
            handles,
            labels,
            frameon=False,
            loc="upper center",
            ncol=len(SERIES_STYLES),
            bbox_to_anchor=(0.5, 1.0),
            columnspacing=2.0,
        )
        figure.savefig(output_path, dpi=dpi)
        plt.close(figure)
    return figure


def make_demo_dataframe() -> pd.DataFrame:
    """Creates a synthetic dataframe in the wide form for trying out the script.

    Returns:
        Dataframe with one row for every combination of parameter values.
    """
    random_generator = np.random.default_rng(0)
    rows = []
    for num_agents, avg_connections, acceptance in itertools.product(
        (40, 100, 250), (2, 5, 10), (0.2, 0.5, 0.8)
    ):
        base = 0.2 + 0.3 * acceptance + 0.0005 * num_agents + 0.01 * avg_connections
        rows.append(
            {
                "num-agents": num_agents,
                "avg-connections": avg_connections,
                "acceptance": acceptance,
                STD_NO_CONF_BIAS_COLUMN: base + random_generator.uniform(-0.05, 0.05),
                STD_CONF_BIAS_COLUMN: 1.3 * base + random_generator.uniform(-0.05, 0.05),
            }
        )
    return pd.DataFrame(rows)


if __name__ == "__main__":
    # Replace the demo dataframe with your own data when using the script.
    demo_output_dir = "-"
    demo_dataframe = make_demo_dataframe()
    print(make_all_plots(demo_dataframe, demo_output_dir))
    make_combined_plot(demo_dataframe, f"{demo_output_dir}/plot_combined.png")
