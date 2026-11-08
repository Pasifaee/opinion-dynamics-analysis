import os

import numpy as np
import pandas as pd

DATA_FOLDER_PATH = "../../data/"
BINS_NUM = 21  # Number of bins in the frequency histograms located in the data files.
PARAMS = ["num-agents", "avg-connections", "acceptance", "confirmation-bias?"]  # Parameters of the model

# Minimum and maximum values of the opinion range defined in the model: [-1, 1].
MIN_OPINION_VALUE = np.float64(-1)
MAX_OPINION_VALUE = np.float64(1)
# Length of a sum of the ranges of opinion considered to be extreme.
# Length of each extreme ranges of opinion considered to be extreme.
EXTREME_RANGE = np.float64(1 / 5)


def get_std_from_frequency_histogram(frequencies: pd.Series, min_value: np.float64,
                                     max_value: np.float64) -> np.float64:
    """
    Calculates approximated standard deviation of data based on its frequency histogram.
    :param frequencies: Frequencies of consecutive bins (the frequency histogram).
    :param min_value: Minimum value (of the first bin).
    :param max_value: Maximum value (of the last bin).
    :return: Approximated standard deviation.
    """
    assert len(frequencies) == BINS_NUM
    bin_width = (max_value - min_value) / BINS_NUM
    values = np.array([min_value + i * bin_width + bin_width / 2 for i in range(BINS_NUM)])
    average = np.average(values, weights=frequencies)
    variance = np.average((values - average) ** 2, weights=frequencies)
    return np.sqrt(variance)


def get_share_of_extremes_from_frequency_histogram(frequencies: pd.Series, extreme_range: np.float64) -> np.float64:
    """
    Calculates the share of extreme values based on their frequency histogram.
    :param frequencies: Frequencies of consecutive bins (the frequency histogram).
    :param extreme_range: Length of each extreme range as a fraction of the total value range.
    :return: Share of observations falling within the extreme ranges.
    """
    assert len(frequencies) == BINS_NUM
    num_of_extreme_bins = round(BINS_NUM * extreme_range)
    if num_of_extreme_bins <= 0:
        return np.float64(0.0)
    elif 2 * num_of_extreme_bins > BINS_NUM:
        return frequencies.sum()
    else:
        return frequencies.iloc[:num_of_extreme_bins].sum() + frequencies.iloc[-num_of_extreme_bins:].sum()


def get_dataframe_from_a_file(file_name, relative_folder_path) -> pd.DataFrame:
    """
    Writes CSV data from the given simulations outcome file located at folder_path into a dataframe. Adds columns
    denoting the simulations' parameters (initial conditions), a column for standard deviation of outcome opinion
    distributions and a column for share of extreme values in a distribution. Assumes that the file name follows the convention
    "[num-steps]steps-[num-agents]-[avg-connections]-[acceptance]-[confirmation-bias?]-[include-influencer?].csv".
    :param file_name: Name of the file.
    :param relative_folder_path: Relative path to folder containing the simulation outcomes data from the current
    folder.
    :return: Data frame containing simulation data from the given file.
    """
    ## Getting parameter values from the file name. Ignoring the first and last parameter ([num-steps]
    # and [include-influencer?]).
    params_values_str = file_name.removesuffix(".csv").split("-")[1:-1]
    params_values = [np.uint(params_values_str[0]), np.uint(params_values_str[1]), np.float64(params_values_str[2]),
                     params_values_str[3] == "true"]
    params_values_dict = dict(zip(PARAMS, params_values))

    ## Creating a data frame from the file.
    df_from_file = pd.read_csv(relative_folder_path + file_name, sep=",", encoding="utf-8", header=None)
    # Naming columns containing histogram frequencies as bins.
    df_from_file.columns = ["bin" + str(i) for i in range(BINS_NUM)]
    df_from_file /= 100  # Getting rid of the percentages.

    df_from_file["share-extremes"] = df_from_file.apply(get_share_of_extremes_from_frequency_histogram,
                                                        args=(np.float64(MIN_OPINION_VALUE),
                                                              np.float64(MAX_OPINION_VALUE),
                                                              np.float64(EXTREME_RANGE
                                                                         )), axis=1)
    df_from_file["std"] = df_from_file.iloc[:, :BINS_NUM].apply(get_std_from_frequency_histogram,
                                                                args=(np.float64(MIN_OPINION_VALUE),
                                                                      np.float64(MAX_OPINION_VALUE)), axis=1)
    # Adding the same values of parameters columns for all rows.
    for (param, param_value) in reversed(params_values_dict.items()):
        df_from_file.insert(0, param, param_value)

    return df_from_file


def build_dataframe_from_files(relative_folder_path) -> pd.DataFrame:
    """
    Writes CSV data from all the simulation outcomes files located at folder_path into one dataframe.
    :param relative_folder_path: Relative path to folder containing the simulation outcomes data from the current
    location.
    :return: Data frame containing all simulation data.
    """
    # # Creating data frame with columns for parameters, frequency histogram bins and standard deviation of the histogram.
    # params = ["num-agents", "avg-connections", "acceptance", "confirmation-bias?"]
    # opinions_df = pd.DataFrame(columns=[*params, *["bin" + str(i) for i in range(BINS_NUM)], "std"])

    data_frames_from_files = []
    # Enumerating over data files.
    folder_entries = os.scandir(relative_folder_path)
    for entry in folder_entries:
        file_name = entry.name if entry.is_file() else None
        if file_name:
            data_frames_from_files.append(get_dataframe_from_a_file(file_name, relative_folder_path))

    return pd.concat(data_frames_from_files)


def build_opinions_dataframe() -> pd.DataFrame:
    return build_dataframe_from_files(DATA_FOLDER_PATH)


def main():
    opinions_df = build_opinions_dataframe()
    print(opinions_df.head())
    print(opinions_df.columns)
    print(opinions_df.shape)
    print(opinions_df.describe())


if __name__ == "__main__":
    main()
