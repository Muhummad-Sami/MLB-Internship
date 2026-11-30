# Take student information
name = input("Enter student name: ")
student_class = input("Enter class: ")

# Take number of subjects
total_subjects = int(input("Enter number of subjects: "))

marks = []
subjects = []

# Take subject names and marks
for i in range(total_subjects):
    subject = input("Enter subject name: ")
    mark = float(input("Enter marks (out of 100): "))

    subjects.append(subject)
    marks.append(mark)

# Calculate average
average = sum(marks) / total_subjects

# Assign grade
if average >= 80:
    grade = "A"
elif average >= 70:
    grade = "B"
elif average >= 60:
    grade = "C"
else:
    grade = "F"

# Display result
print("\n------ Student Result ------")
print("Name:", name)
print("Class:", student_class)

for i in range(total_subjects):
    print(subjects[i], ":", marks[i])

print("Average Marks:", round(average, 2))
print("Grade:", grade)