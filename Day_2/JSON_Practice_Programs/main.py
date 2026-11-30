# - Store student information in a JSON file.
import json

student_info = {
    "name": "Alice",
    "age": 20,
    "grade": "A"
}

with open("student.json", "w") as file:
    json.dump(student_info, file)

# - Read data from a JSON file.

with open("student.json", "r") as file:
    student_data = json.load(file)
    print("Student Data:")
    print(student_data)

# - Update an existing student's information.
with open("student.json", "r") as file:
    student_data = json.load(file)
    student_data["age"] = 21  # Update the student's age
    student_data["grade"] = "A+"  # Update the student's grade

with open("student.json", "w") as file:
    json.dump(student_data, file)

# - Add a new student to the JSON file.
new_student = {
    "name": "Bob",
    "age": 22,
    "grade": "B"
}
with open("student.json", "r") as file:
    student_data = json.load(file)

    if isinstance(student_data, list):
        student_data.append(new_student)
    else:
        student_data = [student_data, new_student]

# - Read the updated JSON file to verify the changes.
with open("student.json", "w") as file:
    json.dump(student_data, file)

with open("student.json", "r") as file:
    updated_student_data = json.load(file)
    print("Updated Student Data:")
    print(updated_student_data)

