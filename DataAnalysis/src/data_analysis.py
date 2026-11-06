import pandas as pd

from dataframe_init import PARAMS, build_opinions_dataframe
from plot_parameter_effects import make_all_tables


def get_mean_stds() -> pd.DataFrame:
    """
    Groups opinions dataframe by parameter combinations and computes a mean of standard deviation ('std') column for
    each group. Builds a dataframe containing the results.
    :return: Dataframe with columns for each parameter and 'std' column containing mean standard deviation of opinion
    distributions for the parameters combination given by the columns.
    """
    opinions_df = build_opinions_dataframe()
    group_means = opinions_df.groupby(PARAMS).mean()
    group_means = group_means.reset_index().drop(columns=group_means.columns[4:-1])

    return group_means


def main():
    output_dir = "../plots"
    print(make_all_tables(get_mean_stds(), output_dir, color_by_order=True))


if __name__ == "__main__":
    main()
