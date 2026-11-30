import json
import os

# Load Students
def load_students():
    if os.path.exists("students.json"):
        try:
            with open("students.json", "r") as file:
                return json.load(file)
        except:
            return []
    return []


students = load_students()


# Save Students
def save_students():
    with open("students.json", "w") as file:
        json.dump(students, file, indent=4)


# Add Student
def add_student():
    name = input("Enter student name: ").strip()
    roll_no = input("Enter student roll number: ").strip()
    age = input("Enter student age: ").strip()
    course = input("Enter student course: ").strip()

    if not name or not roll_no or not age or not course:
        print("All fields are required!")
        return

    try:
        age = int(age)
        if age <= 0:
            print("Age must be greater than zero!")
            return
    except ValueError:
        print("Invalid age!")
        return

    for student in students:
        if student["roll_no"] == roll_no:
            print("Roll Number already exists!")
            return

    student = {
        "name": name,
        "roll_no": roll_no,
        "age": age,
        "course": course
    }

    students.append(student)
    save_students()
    print("Student added successfully!")


# View Students
def view_students():
    if not students:
        print("No students found.")
        return

    for idx, student in enumerate(students, start=1):
        print(f"{idx}. Name: {student['name']}, Roll No: {student['roll_no']}, Age: {student['age']}, Course: {student['course']}")


# Search Student
def search_student():
    roll_no = input("Enter roll number to search: ").strip()

    for student in students:
        if student["roll_no"] == roll_no:
            print(student)
            return

    print("Student not found!")


# Update Student
def update_student():
    roll_no = input("Enter roll number to update: ").strip()

    for student in students:
        if student["roll_no"] == roll_no:

            name = input("Enter new name: ").strip()
            age = input("Enter new age: ").strip()
            course = input("Enter new course: ").strip()

            if age:
                try:
                    age = int(age)
                    if age <= 0:
                        print("Invalid age!")
                        return
                    student["age"] = age
                except ValueError:
                    print("Age must be a number!")
                    return

            if name:
                student["name"] = name

            if course:
                student["course"] = course

            save_students()
            print("Student updated successfully!")
            return

    print("Student not found!")


# Delete Student
def delete_student():
    roll_no = input("Enter roll number to delete: ").strip()

    for student in students:
        if student["roll_no"] == roll_no:
            students.remove(student)
            save_students()
            print("Student deleted successfully!")
            return

    print("Student not found!")


# Main Menu
while True:

    print("\n===== STUDENT MANAGEMENT SYSTEM =====")
    print("1. Add Student")
    print("2. View All Students")
    print("3. Search Student")
    print("4. Update Student")
    print("5. Delete Student")
    print("6. Total Students")
    print("7. Exit")

    try:
        choice = int(input("Enter your choice: "))

        if choice == 1:
            add_student()

        elif choice == 2:
            view_students()

        elif choice == 3:
            search_student()

        elif choice == 4:
            update_student()

        elif choice == 5:
            delete_student()

        elif choice == 6:
            print("Total Students:", len(students))

        elif choice == 7:
            print("Exiting Student Management System...")
            break

        else:
            print("Invalid choice!")

    except ValueError:
        print("Please enter a valid number!")
