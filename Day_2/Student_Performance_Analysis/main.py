import pandas as pd

df = pd.read_csv("students.csv")
print(df)

print("\nDataset Information:")
print(df.info())

print("\nFirst 5 Students:")
print(df.head())

print("\nStatistical Summary:")
print(df.describe())

print("\nLast 5 Students:")
print(df.tail())

print("\nShape Of DataSet:")
print(df.shape)

print("\nTotal Columns:")
print(df.columns)

# - Calculate average marks for each subject.
Subjects = [
    "Python", "Math", "Statistics", "AI"
]

Subjects_Avg = df[Subjects].mean()
print("\nAverage Marks:")
print(Subjects_Avg)

# - Identify the top 5 performing students.

df["Averages"] = df[Subjects].mean(axis=1)
top_students = df.nlargest(5,"Averages")
print("\nTop 5 Performing Students:")
print(top_students[["Roll_No", "Name", "Averages"]])

#  - Find students scoring below the average.

Class_Avg = df["Averages"].mean()
print("\nClass Average:", Class_Avg)

below_Avg = df[df["Averages"] < Class_Avg]
print("\nStudents Below Class Average:")
print(below_Avg[["Roll_No", "Name", "Averages"]])

#  - Display the total number of students.

total_students = len(df)
print("\nTotal Students:", total_students)

# - Save the cleaned or analyzed dataset as a new CSV file.

df.to_csv("analyzed_students.csv", index=False)
print("\nAnalyzed dataset saved successfully!")


