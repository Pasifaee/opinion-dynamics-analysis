import pandas as pd

from plot_confirmation_bias_effects import make_all_plots, make_combined_plot
from plot_parameter_effects import make_all_tables
from plot_polarization_box_plots import make_boxplot
from dataframe_init import PARAMS, build_opinions_dataframe, BINS_NUM


def get_mean_stds_df(opinions_df: pd.DataFrame) -> pd.DataFrame:
    """
    Groups opinions dataframe by parameter combinations and computes a mean of standard deviation ('std') column for
    each group. Builds a dataframe containing the results.
    :return: Opinions dataframe with columns for each parameter and 'std' column containing mean standard deviation
    of opinion distributions for the parameters combination given by the columns.
    """
    group_means = opinions_df.groupby(PARAMS).mean()
    group_means = group_means.reset_index().drop(columns=group_means.columns[:BINS_NUM])

    return group_means


def get_confirmation_bias_effect_df(mean_stds: pd.DataFrame) -> pd.DataFrame:
    """
    Transposes opinions dataframe by replacing "confirmation-bias?" and "std"/"share-extremes" columns with:
    "std-conf-bias", "std-no-conf-bias", "share-extremes-conf-bias" and "share-extremes-no-conf-bias".
    :param mean_stds: Opinions dataframe with means of standard deviations and shares of extremes for each
                      parameters combination.
    :return: Transposed opinions dataframe.
    """
    transposed = mean_stds.pivot(
        index=["num-agents", "avg-connections", "acceptance"],
        columns="confirmation-bias?",
        values=["std", "share-extremes"]
    )
    transposed.columns = [
        {
            ("std", True): "std-conf-bias",
            ("std", False): "std-no-conf-bias",
            ("share-extremes", True): "share-extremes-conf-bias",
            ("share-extremes", False): "share-extremes-no-conf-bias",
        }[column]
        for column in transposed.columns
    ]
    return transposed.reset_index()


def main():
    opinions_dataframe = build_opinions_dataframe()
    print(opinions_dataframe.describe())
    # Generating tables.
    opinions_mean_stds_dataframe = get_mean_stds_df(opinions_dataframe)
    print(make_all_tables(opinions_mean_stds_dataframe, output_dir="../plots", color_by_order=True))
    # Generating plots.
    opinions_conf_bias_effect_dataframe = get_confirmation_bias_effect_df(opinions_mean_stds_dataframe)
    print(make_all_plots(opinions_conf_bias_effect_dataframe, output_dir="../plots"))
    make_combined_plot(opinions_conf_bias_effect_dataframe, "../plots/std/plot_combined.png", dependent_variable="std")
    make_combined_plot(opinions_conf_bias_effect_dataframe, "../plots/share-extremes/plot_combined.png",
                       dependent_variable="share-extremes")
    print(make_boxplot(opinions_dataframe, "../plots", "png"))


if __name__ == "__main__":
    main()
