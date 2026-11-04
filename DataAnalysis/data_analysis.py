import os

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

DATA_FOLDER_PATH = ("../opinionDistributionsCSV/")
BINS_NUM = 21 # Number of bins in the frequency histograms located in the data files.
PARAMS = ["num-agents", "avg-connections", "acceptance", "confirmation-bias?"] # Parameters of the model

# Minimum and maximum values of the opinion range defined in the model: [-1, 1.05].
MIN_OPINION_VALUE = np.float64(-1)
MAX_OPINION_VALUE = np.float64(1.05)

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

def get_data_frame_from_a_file(file_name, relative_folder_path) -> pd.DataFrame:
    """
    Writes CSV data from the given simulations outcome file located at folder_path into a dataframe. Adds columns
    denoting the simulations' parameters (initial conditions) and a column for standard deviation of outcome opinion
    distributions. Assumes that the file name follows the convention
    "[num-steps]steps-[num-agents]-[avg-connections]-[acceptance]-[confirmation-bias?]-[include-influencer?].csv".
    :param relative_folder_path: Relative path to folder containing the simulation outcomes data from the current
    folder.
    :return: Data frame containing simulation data from the given file.
    """
    ## Getting parameter values from the file name. Ignoring the first and last parameter ([num-steps]
    # and [include-influencer?]).
    params_values_str = file_name.removesuffix(".csv")
    params_values = dict(zip(PARAMS, params_values_str.split("-")[1:-1]))

    ## Creating a data frame from the file.
    df_from_file = pd.read_csv(relative_folder_path + file_name, sep=",", encoding="utf-8", header=None)
    # Naming columns containing histogram frequencies as bins.
    df_from_file.columns = ["bin" + str(i) for i in range(BINS_NUM)]
    df_from_file /= 100 # Getting rid of the percentages.
    df_from_file["std"] = df_from_file.apply(get_std_from_frequency_histogram,
                                             args=(np.float64(MIN_OPINION_VALUE),
                                                   np.float64(MAX_OPINION_VALUE)), axis=1)
    # Adding the same values of parameters columns for all rows.
    for (param, param_value) in reversed(params_values.items()):
        df_from_file.insert(0, param, param_value)

    return df_from_file

def merge_data_files(relative_folder_path) -> pd.DataFrame:
    """
    Writes CSV data from all the simulation outcomes files located at folder_path into one dataframe.
    :param relative_folder_path: Relative path to folder containing the simulation outcomes data from the current
    location.
    :return: Data frame containing all simulation data.
    """
    # Creating data frame with columns for parameters, frequency histogram bins and standard deviation of the histogram.
    params = ["num-agents", "avg-connections", "acceptance", "confirmation-bias?"]
    data_frame = pd.DataFrame(columns=[*params, *["bin" + str(i) for i in range(BINS_NUM)], "std"])

    # Enumerating over data files.
    folder_entries = os.scandir(relative_folder_path)
    for entry in folder_entries:
        file_name = entry.name if entry.is_file() else None
        if file_name:
            # print(get_data_frame_from_a_file(file_name, relative_folder_path).head())
            break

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
