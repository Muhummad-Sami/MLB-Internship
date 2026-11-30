students = []

# Add Student

def add_student():
    name = input("Enter student name: ").strip()
    roll_no = input("Enter student roll number: ").strip()
    age = input("Enter student age: ").strip()
    course = input("Enter student course: ").strip()

    student = {
        "name": name,
        "roll_no": roll_no,
        "age": age,
        "course": course
    }

    if not name or not roll_no or not age or not course:
        print("All fields are required! Student not added.")
        return

    for Exiting_student in students:
        if Exiting_student["roll_no"] == roll_no:
            print("Roll Number already exists!")
            return

    students.append(student)
    print(f"Student {name} added successfully!")

# View Students
def view_students():
    if not students:
        print("No students found.")
        return

    print("\n===== STUDENT LIST =====")
    for idx, student in enumerate(students, start=1):
        print(f"{idx}. Name: {student['name']}, Roll No: {student['roll_no']}, Age: {student['age']}, Course: {student['course']}")

# Search Student
def search_student():
    roll_no = input("Enter student roll number to search: ").strip()
    for student in students:
        if student["roll_no"] == roll_no:
            print("Student Found!")
            print("Name:", student["name"])
            print("Roll Number:", student["roll_no"])
            print("Age:", student["age"])
            print("Course:", student["course"])
            return

    print("Student not found!")

# Update Student
def update_student():
    roll_no = input("Enter student roll number to update: ").strip()
    for student in students:
        if student['roll_no'] == roll_no:
            print(f"Current Details: Name: {student['name']}, Roll No: {student['roll_no']}, Age: {student['age']}, Course: {student['course']}")
            name = input("Enter new name (leave blank to keep current): ").strip()
            age = input("Enter new age (leave blank to keep current): ").strip()
            course = input("Enter new course (leave blank to keep current): ").strip()

            if name:
                student['name'] = name
            if age:
                student['age'] = age
            if course:
                student['course'] = course

            print("Student details updated successfully!")
            return
    print("Student not found.")

# Delete Student
def delete_student():
    roll_no = input("Enter student roll number to delete: ").strip()
    for student in students:
        if student["roll_no"] == roll_no:
            students.remove(student)
            print("Student deleted successfully!")
            return
    print("Student not found.")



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

    choice = input("Enter your choice: ").strip()

    if choice == "1":
        add_student()

    elif choice == "2":
        view_students()

    elif choice == "3":
        search_student()

    elif choice == "4":
        update_student()

    elif choice == "5":
        delete_student()

    elif choice == "6":
        print("Total Students:", len(students))

    elif choice == "7":
        print("Exiting Student Management System...")
        break

    else:
        print("Invalid choice! Please try again.")
