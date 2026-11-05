"""Generate summary tables (PNG) of how 'std' changes with a main parameter.

For each main parameter in PARAMETERS, two tables are produced: one for
confirmation-bias? == False and one for confirmation-bias? == True. The rows and
columns of a table are the values of the two remaining parameters. Each cell shows:

    * order:     "ascending", "descending" or "other" (behaviour of std as the
                 main parameter rises),
    * max - min: maximum of std minus minimum of std over the main parameter,
    * max / min: maximum of std divided by minimum of std over the main parameter.

The input dataframe is expected to contain exactly one row per combination of
parameter values and strictly positive 'std' values.
"""

import itertools
from typing import List, Tuple

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.patches import Patch
from matplotlib.table import Table

from dataframe_init import build_opinions_dataframe, PARAMS

PARAMETERS = ["num-agents", "avg-connections", "acceptance"]
BIAS_COLUMN = "confirmation-bias?"
STD_COLUMN = "std"

# Background colours of the cells, used when the colouring by order is enabled.
ORDER_COLORS = {
    "ascending": "#c7e9c0",
    "descending": "#fcbba1",
    "other": "#e0e0e0",
}
HEADER_COLOR = "#eeeeee"


def compute_characteristics(
        group: pd.DataFrame, main_parameter: str
) -> Tuple[str, float, float]:
    """Computes how std changes when the main parameter rises.

    Args:
        group: Rows of the dataframe that share the values of all the remaining
            parameters, so they differ only in the main parameter.
        main_parameter: Name of the column that is the main parameter.

    Returns:
        A tuple (order, difference, ratio), where order is "ascending" if std
        rises at every step of the main parameter, "descending" if it falls at
        every step and "other" otherwise; difference is max(std) - min(std) and
        ratio is max(std) / min(std).
    """
    std_values = group.sort_values(main_parameter)[STD_COLUMN].to_numpy()
    step_changes = np.diff(std_values)

    if np.all(step_changes > 0):
        order = "ascending"
    elif np.all(step_changes < 0):
        order = "descending"
    else:
        order = "other"

    max_std, min_std = std_values.max(), std_values.min()
    return order, max_std - min_std, max_std / min_std


def build_cell_contents(
        data: pd.DataFrame,
        main_parameter: str,
        row_parameter: str,
        column_parameter: str,
        decimals: int,
) -> Tuple[List[List[str]], List[List[str]]]:
    """Builds the text and the order of every cell of a table.

    Args:
        data: Dataframe already filtered to a single value of confirmation-bias?.
        main_parameter: Name of the parameter whose influence on std is described.
        row_parameter: Name of the parameter whose values form the rows.
        column_parameter: Name of the parameter whose values form the columns.
        decimals: Number of decimal places used for numbers in the cells.

    Returns:
        A tuple (cell_texts, cell_orders). Both are lists of rows, each row being
        a list with one entry per column of the table.
    """
    row_values = sorted(data[row_parameter].unique())
    column_values = sorted(data[column_parameter].unique())

    cell_texts, cell_orders = [], []
    for row_value in row_values:
        text_row, order_row = [], []
        for column_value in column_values:
            group = data[
                (data[row_parameter] == row_value)
                & (data[column_parameter] == column_value)
                ]
            order, difference, ratio = compute_characteristics(group, main_parameter)
            text_row.append(
                f"{order}\n"
                f"max - min: {difference:.{decimals}f}\n"
                f"max / min: {ratio:.{decimals}f}"
            )
            order_row.append(order)
        cell_texts.append(text_row)
        cell_orders.append(order_row)
    return cell_texts, cell_orders


def add_corner_cell(table: Table, row_parameter: str, column_parameter: str) -> None:
    """Adds the top-left cell that names the row and column parameters.

    Args:
        table: Matplotlib table to which the cell is added.
        row_parameter: Name of the parameter whose values form the rows.
        column_parameter: Name of the parameter whose values form the columns.
    """
    # The corner cell copies the size of the first column header cell.
    reference_cell = table[0, 0]
    table.add_cell(
        0,
        -1,
        width=reference_cell.get_width(),
        height=reference_cell.get_height(),
        text=f"{row_parameter} ↓ / {column_parameter} →",
        loc="center",
        facecolor=HEADER_COLOR,
    )
    corner_text = table[0, -1].get_text()
    corner_text.set_fontsize(8)
    corner_text.set_fontweight("bold")


def style_cells(
        table: Table, cell_orders: List[List[str]], color_by_order: bool
) -> None:
    """Styles the borders and backgrounds of the table cells.

    Args:
        table: Matplotlib table to be styled.
        cell_orders: Order ("ascending", "descending" or "other") of every body
            cell, as returned by build_cell_contents.
        color_by_order: Whether to colour the body cells according to their order.
    """
    for (row_index, column_index), cell in table.get_celld().items():
        cell.set_linewidth(0.6)
        is_header = row_index == 0 or column_index == -1
        if is_header:
            cell.set_facecolor(HEADER_COLOR)
            is_corner = (row_index, column_index) == (0, -1)
            if not is_corner:
                cell.set_text_props(weight="bold")
        elif color_by_order:
            # Body cells start at row 1, so the order list is shifted by one.
            cell.set_facecolor(ORDER_COLORS[cell_orders[row_index - 1][column_index]])


def make_table(
        df: pd.DataFrame,
        main_parameter: str,
        bias_value: bool,
        output_path: str,
        decimals: int = 3,
        color_by_order: bool = False,
        show_title: bool = True,
        dpi: int = 300,
) -> None:
    """Creates one table image for a main parameter and a confirmation-bias? value.

    Args:
        df: Dataframe with one row per combination of parameter values.
        main_parameter: Parameter whose influence on std is described.
        bias_value: Value of confirmation-bias? for which the table is made.
        output_path: Path of the PNG file to be written.
        decimals: Number of decimal places used for numbers in the cells.
        color_by_order: Whether to colour the cells according to their order and
            add a legend.
        show_title: Whether to add a title above the table.
        dpi: Resolution of the saved image.
    """
    row_parameter, column_parameter = [
        parameter for parameter in PARAMETERS if parameter != main_parameter
    ]
    data = df[df[BIAS_COLUMN] == bias_value]
    row_values = sorted(df[row_parameter].unique())
    column_values = sorted(df[column_parameter].unique())

    cell_texts, cell_orders = build_cell_contents(
        data, main_parameter, row_parameter, column_parameter, decimals
    )

    figure_width = 2.6 * len(column_values) + 2.0
    figure_height = 0.62 * (len(row_values) + 1) + 1.3
    figure, axes = plt.subplots(figsize=(figure_width, figure_height))
    axes.axis("off")

    table = axes.table(
        cellText=cell_texts,
        rowLabels=[f"{value:g}" for value in row_values],
        colLabels=[f"{value:g}" for value in column_values],
        cellLoc="center",
        loc="center",
    )
    table.auto_set_font_size(False)
    table.set_fontsize(9)
    table.scale(1, 3.2)
    add_corner_cell(table, row_parameter, column_parameter)
    style_cells(table, cell_orders, color_by_order)

    # Find the horizontal centre of the whole table (including the row labels)
    # in axes coordinates, so that the title and legend can be centred on it.
    figure.canvas.draw()
    table_bbox = table.get_window_extent(figure.canvas.get_renderer())
    table_bbox = table_bbox.transformed(axes.transAxes.inverted())
    table_center_x = (table_bbox.x0 + table_bbox.x1) / 2

    if color_by_order:
        legend_handles = [
            Patch(facecolor=color, edgecolor="black", linewidth=0.6, label=order)
            for order, color in ORDER_COLORS.items()
        ]
        axes.legend(
            handles=legend_handles,
            loc="lower center",
            bbox_to_anchor=(table_center_x, -0.06),
            ncol=len(legend_handles),
            frameon=False,
            fontsize=9,
            title=f"order of std as {main_parameter} rises",
            title_fontsize=9,
        )
    if show_title:
        axes.set_title(
            f"Effect of {main_parameter} on std "
            f"({BIAS_COLUMN} = {str(bias_value).lower()})",
            fontsize=11,
            pad=8,
            x=table_center_x,
        )

    figure.savefig(output_path, dpi=dpi, bbox_inches="tight")
    plt.close(figure)


def make_all_tables(
        df: pd.DataFrame,
        output_dir: str = ".",
        decimals: int = 3,
        color_by_order: bool = False,
        show_title: bool = True,
        dpi: int = 300,
) -> List[str]:
    """Creates the tables for every main parameter and both bias values.

    One PNG file is written for each pair (main parameter, confirmation-bias?
    value), i.e. 6 files in total.

    Args:
        df: Dataframe with the columns 'num-agents', 'avg-connections',
            'acceptance', 'confirmation-bias?' (boolean) and 'std'.
        output_dir: Directory in which the PNG files are saved.
        decimals: Number of decimal places used for numbers in the cells.
        color_by_order: Whether to colour the cells according to their order and
            add a legend.
        show_title: Whether to add a title above each table.
        dpi: Resolution of the saved images.

    Returns:
        Paths of the created files.
    """
    output_paths = []
    for main_parameter, bias_value in itertools.product(PARAMETERS, [False, True]):
        output_path = (
            f"{output_dir}/table_{main_parameter}_bias_{str(bias_value).lower()}.png"
        )
        make_table(
            df,
            main_parameter,
            bias_value,
            output_path,
            decimals,
            color_by_order,
            show_title,
            dpi,
        )
        output_paths.append(output_path)
    return output_paths


def make_demo_dataframe() -> pd.DataFrame:
    """Creates a synthetic dataframe for trying out the script.

    Returns:
        Dataframe with one row for every combination of parameter values.
    """
    random_generator = np.random.default_rng(0)
    rows = []
    for num_agents, avg_connections, acceptance, bias in itertools.product(
            (40, 100, 250), (2, 5, 10), (0.2, 0.5, 0.8), (False, True)
    ):
        # Make the results monotonic for one value of avg-connections.
        is_monotonic_case = avg_connections == 5
        trend = (0.3 if bias else -0.3) * acceptance if is_monotonic_case else 0.0
        noise = 0.0 if is_monotonic_case else random_generator.uniform(-0.2, 0.2)
        rows.append(
            {
                "num-agents": num_agents,
                "avg-connections": avg_connections,
                "acceptance": acceptance,
                BIAS_COLUMN: bias,
                STD_COLUMN: 0.5 + trend + noise,
            }
        )
    return pd.DataFrame(rows)


def get_mean_stds() -> pd.DataFrame:
    opinions_df = build_opinions_dataframe()
    group_means = opinions_df.groupby(PARAMS).mean()
    group_means = group_means.reset_index().drop(columns=group_means.columns[4:-1])

    return group_means


def main():
    # Replace the demo dataframe with your own data when using the script.
    # demo_output_dir = "demo"
    # print(make_all_tables(make_demo_dataframe(), demo_output_dir, color_by_order=True))
    output_dir = "../plots"
    print(make_all_tables(get_mean_stds(), output_dir, color_by_order=True))


if __name__ == "__main__":
    main()
