import pandas as pd

df = pd.read_csv("collectedData/opinion_distributions.csv", sep=",", encoding="utf-8", header=None)
print(df.head())
# df.info()
# df.describe()
