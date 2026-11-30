import pandas as pd

#  - Load the dataset.

df = pd.read_csv("Titanic-Dataset.csv")
# print(df.head())

# - Display the first and last five rows.
print("1st Five Rows")
print(df.head(5))

print("Last Five Rows")
print(df.tail(5))

# - Display dataset information.

print(df.info())

# - Find missing values.

print(df.isnull().sum())

# - Filter data based on a condition.
survived = df[df["Survived"] == 1]
print(survived)

not_survived = df[df["Survived"] == 0]
print(not_survived)

adults = df[df["Age"] > 30]
print(adults)

female = df[df["Sex"] == "female"]
print(female)

male = df[df["Sex"] == "male"]
print(male)

# - Calculate summary statistics.
print(df.describe())