# ML Bench Internship - Day 1

## Overview

Day 1 focused on learning Python fundamentals and applying them through practical exercises and two beginner-level applications. The work covered core data structures, conditional logic, loops, functions, dictionaries, user input, and basic command-line program design.

## What I Learned Today

### Python Basics

- Used variables and input/output operations.
- Performed arithmetic calculations with Python.
- Used `for` loops and `while` loops.
- Applied `if`, `elif`, and `else` conditions.
- Converted values between strings, integers, floats, lists, and tuples.
- Used built-in functions such as `sum()`, `len()`, `max()`, `min()`, `sorted()`, `set()`, `count()`, and `round()`.

### Lists

- Stored and processed collections of values.
- Found the largest and second-largest numbers.
- Removed duplicate values using a set.
- Reversed a list with slicing.
- Found common elements between two lists.
- Used the `sort()` method and sorted-copy approach.

### Dictionaries

- Created a structured student record.
- Stored subject names and marks as key-value pairs.
- Calculated the average of dictionary values.
- Counted word frequencies in a sentence.
- Normalized words to lowercase and removed sentence punctuation.

### Sets

- Created sets and removed duplicate values.
- Found unique values.
- Performed union and intersection operations.

### Tuples

- Counted the occurrences of a value in a tuple.
- Converted tuples to lists and lists back to tuples.
- Checked Python data types with `type()`.

### Functions and Program Structure

- Organized repeated operations into functions.
- Used parameters and return values in application logic.
- Built interactive menu-based programs.
- Used string stripping and validation for cleaner user input.
- Used loops to add, search, update, and delete records.

## Day 1 Projects

### 1. Python Practice Problems

Located in [Practice_Problems](Practice_Problems/), this folder contains exercises for:

- [lists.py](Practice_Problems/lists.py): largest and second-largest values, duplicate removal, list reversal, and common elements.
- [Dicts.py](Practice_Problems/Dicts.py): student records, average marks, and word-frequency counting.
- [sets.py](Practice_Problems/sets.py): unique values, union, and intersection.
- [tuples.py](Practice_Problems/tuples.py): element counting and tuple/list conversion.

### 2. Student Grading System

[Student_Grading_System/main.py](Student_Grading_System/main.py) is an interactive console application that:

- Accepts a student's name and class.
- Accepts the number of subjects.
- Collects subject names and marks.
- Calculates the total average.
- Assigns grades using these ranges:
  - `A`: 80 or above
  - `B`: 70 to 79.99
  - `C`: 60 to 69.99
  - `F`: below 60
- Displays the complete student result.

### 3. Student Record Management System

[Student_Record_Management/main.py](Student_Record_Management/main.py) is a menu-based CRUD application that manages student records in memory.

It supports:

1. Adding a student
2. Viewing all students
3. Searching by roll number
4. Updating existing student details
5. Deleting a student
6. Displaying the total number of students
7. Exiting the application

Each student record contains a name, roll number, age, and course.

## Challenges Faced

### Understanding Data Structure Behavior

- Lists allow duplicate values, while sets automatically remove duplicates.
- Tuples are immutable, unlike lists.
- Dictionaries store data as key-value pairs instead of ordered positional values.

### Finding the Second-Largest Value

- Sorting the original list could change the list's original order.
- A list could contain duplicate values.

### Counting Words with Punctuation

Words such as `"sentence."` could be counted separately unless punctuation and capitalization were normalized.

### Handling User Input

Some input values could be blank or invalid, especially when students were created or grades were entered.

### Implementing the Student Record System

The menu, validation, duplicate roll-number checking, updating, searching, and deletion logic needed to work together consistently.

## Solutions Implemented

### Data Structure Problems

- Used `set()` to remove duplicates and find common elements.
- Used slicing to reverse a list without modifying the original list in place.
- Used `sorted(set(Numbers))` to find the second-largest unique value.
- Used tuple methods such as `count()` and converted tuples to lists where modifications were required.

### Dictionary and Text Processing

- Used `sum(Marks.values())` and `len(Marks)` to calculate the average.
- Converted words to lowercase and removed periods with `strip(".")`.
- Used a dictionary to accumulate and display word frequencies.

### Grading Logic

- Stored entered subject names and marks in separate lists.
- Calculated the average using `sum(marks) / total_subjects`.
- Used ordered grade conditions so the highest matching grade was assigned first.
- Used `round()` to display the average with two decimal places.

### Student Record Validation

- Used `.strip()` to remove unnecessary whitespace.
- Checked that all required fields contain values before adding a student.
- Prevented duplicate roll numbers.
- Used a loop to search, update, or delete records by roll number.
- Added blank-value support for updates, allowing users to preserve existing fields.
- Added checks for an empty student list and invalid menu choices.

### Development Environment

- Created and used a Python virtual environment named `myvenv`.
- Used local project folders to separate practice problems from application projects.
- Added `myvenv/` to [.gitignore](Practice_Problems/.gitignore) so virtual environment files are not tracked.

## Skills and Concepts Applied

- Python syntax and data types
- Lists, tuples, sets, and dictionaries
- Loops and conditional statements
- Functions and program modularity
- Input validation
- CRUD operations
- In-memory data storage
- Console menu design
- Basic error prevention
- Virtual environment setup

## Conclusion

Day 1 provided a practical introduction to Python programming and problem-solving. I built a foundation in core data structures and used that knowledge to create a student grading application and a student record management system. These projects reinforced the importance of validation, clear program structure, and testing logic step by step.