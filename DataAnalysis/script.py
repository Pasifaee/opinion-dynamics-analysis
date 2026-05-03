import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

df = pd.read_csv("../collectedData/opinion_distributions.csv", sep=",", encoding="utf-8", header=None)
print(df.head())
print(type(df.iloc[0][0]))

# TODO: narysować wykres
# TODO: policzyć średnią wariancję
# TODO: grupować dla różnych warunków początkowych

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

def get_standard_devs(df):
    stds = []
    for i in range(len(df)):
        weights = df.iloc[i].tolist()
        values = np.linspace(-1, 1.05, len(weights)) # TODO: determine better values (prbly should be means
        # of a bin range + why are there 21 bins with width 0.1 and opinion range -1 to 1.05 in the model??)

        weighted_mean = np.sum(values * weights) / np.sum(weights)
        variance = np.sum(weights * (values - weighted_mean)**2) / np.sum(weights)
        stds.append(np.sqrt(variance))
    return stds

print(get_standard_devs(df))
draw_plots(df)
