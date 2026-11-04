import os

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

DATA_FOLDER_PATH = ("../opinionDistributionsCSV/")

# Minimum and maximum values of the opinion range defined in the model: [-1, 1.05].
MIN_OPINION_VALUE = np.float64(-1)
MAX_OPINION_VALUE = np.float64(1.05)
# Number of bins in the frequency histograms located in the data files.
BINS_NUM = 21

def get_std_from_frequency_histogram(frequencies: pd.Series, min_value: np.float64, max_value: np.float64) -> np.float64:
    """
    Calculates approximated standard deviation of data based on its frequency histogram.
    :param frequencies: Frequencies of consecutive bins (the frequency histogram).
    :param min_value: Minimum value (of the first bin).
    :param max_value: Maximum value (of the last bin).
    :return: Approximated standard deviation.
    """
    bin_width = (max_value - min_value) / BINS_NUM
    values = np.array([min_value + i * bin_width + bin_width / 2 for i in range(BINS_NUM)])
    average = np.average(values, weights=frequencies)
    variance = np.average((values - average) ** 2, weights=frequencies)
    return np.sqrt(variance)


def merge_data_files(relative_folder_path) -> pd.DataFrame:
    """
    Writes CSV data from all the simulation outcomes files located at folder_path into one dataframe. Adds columns
    denoting each simulation's parameters (initial conditions). Assumes that the file names follow the convention
    "[num-steps]steps-[num-agents]-[avg-connections]-[acceptance]-[confirmation-bias?]-[include-influencer?].csv".
    :param relative_folder_path: Relative path to folder containing the simulation outcomes data from the current
    folder.
    :return: Data frame containing all simulation data.
    """
    # Creating data frame with columns for parameters, frequency histogram bins and standard deviation of the histogram.
    data_frame = pd.DataFrame(columns=["num-agents", "avg-connections", "acceptance", "confirmation-bias?",
                                       *["bin" + str(i) for i in range(BINS_NUM)], "std"])
    print(data_frame)
    params = ["num-agents", "avg-connections", "acceptance", "confirmation-bias?", "include-influencer?"]
    folder_entries = os.scandir(relative_folder_path)
    for entry in folder_entries:
        file_name = entry.name if entry.is_file() else None
        if file_name:
            params_values_str = file_name.removesuffix(".csv")
            # Getting parameter values. Ignoring the first and last parameter ([num-steps] and [include-influencer?]).
            params_values = params_values_str.split("-")[1:-1]

            df_from_file = pd.read_csv(relative_folder_path + file_name, sep=",", encoding="utf-8", header=None)
            # print(df_from_file.head())

    return data_frame

def create_opinion_dynamics_dataframe() -> pd.DataFrame:
    opinions_df = pd.read_csv("../opinionDistributionsCSV/2000steps-100-5-0.5-false-false.csv", sep=",", encoding="utf-8", header=None)
    # Naming columns containing histogram frequencies as bins.
    opinions_df.columns = ["bin" + str(i) for i in range(opinions_df.shape[1])]
    opinions_df /= 100 # Getting rid of the percentages.

    # Adding a standard deviation column.
    opinions_df["std"] = opinions_df.apply(get_std_from_frequency_histogram,
                                           args=(np.float64(MIN_OPINION_VALUE), np.float64(MAX_OPINION_VALUE)), axis=1)

    return opinions_df


def main():
    ## Debug
    # print(get_std_from_frequency_histogram(df.iloc[0] / 100, min_value=np.float64(-1), max_value=np.float64(1.05)))
    # print(create_opinion_dynamics_dataframe().head())
    merge_data_files(DATA_FOLDER_PATH)
    ##

if __name__ == "__main__":
    main()

'''
# TODO: narysować wykres
# TODO: policzyć średnią wariancję
# TODO: grupować dla różnych warunków początkowych
'''
'''
def draw_plots(opinions_df):
    plt_rows, plt_cols = 2, 4
    fig, axes = plt.subplots(plt_rows, plt_cols, sharey="all")

    for row in range(plt_rows):
        for col in range(plt_cols):
            opinions = opinions_df.iloc[plt_cols * row + col]
            x = np.linspace(0, 1, len(opinions))
            spacing = x[1] - x[0]
            width = spacing * 0.9

            axes[row, col].bar(x, opinions, width=width)

    plt.tight_layout()
    plt.show()
'''
