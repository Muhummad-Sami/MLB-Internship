# ML Bench Internship - Day 2

## Overview

Day 2 introduced intermediate Python concepts for working with files, structured JSON data, NumPy arrays, and Pandas DataFrames. The day also included a student performance analysis project and a JSON-backed student record management system.

## Topics Covered

- Reading, writing, and appending text files
- Counting lines in a text file
- Serializing and deserializing JSON data
- Creating and updating JSON records
- NumPy 1D and 2D arrays
- Array arithmetic, statistics, reshaping, slicing, and indexing
- Loading CSV datasets with Pandas
- Inspecting, filtering, and summarizing DataFrames
- Calculating student averages and identifying top or below-average performers
- Building a persistent console-based CRUD application

## Projects and Practice Files

### 1. File Handling Practice

[File_Handling_Practice_Programs/main.py](File_Handling_Practice_Programs/main.py) creates `sample.txt`, reads it, appends a new line, reads the updated content, and counts the number of lines.

### 2. JSON Practice

[JSON_Practice_Programs/main.py](JSON_Practice_Programs/main.py) demonstrates storing, loading, updating, and adding student information in `student.json`.

### 3. NumPy Practice

[Numpy_Practice_Programs/main.py](Numpy_Practice_Programs/main.py) covers:

- 1D and 2D arrays
- Addition-style subtraction, multiplication, and division operations
- Maximum, minimum, mean, and sum
- Array reshaping
- Array slicing and indexing

### 4. Pandas Practice

[Pandas_Practice_Programs/main.py](Pandas_Practice_Programs/main.py) loads `Titanic-Dataset.csv` and:

- Displays the first and last five rows
- Displays dataset information
- Finds missing values
- Filters survivors, non-survivors, adults, and passengers by sex
- Calculates summary statistics

### 5. Student Performance Analysis

[Student_Performance_Analysis/main.py](Student_Performance_Analysis/main.py) analyzes `students.csv`, which contains 10 students and scores for Python, Math, Statistics, and AI.

The script:

- Displays dataset information and summary statistics
- Calculates the average of each subject
- Calculates each student's overall average
- Identifies the top five students
- Finds students below the class average
- Displays the total number of students
- Saves the results to `analyzed_students.csv`

### 6. Student Record Management System

[Student_Record_Management_System/main.py](Student_Record_Management_System/main.py) provides a JSON-backed menu application with:

1. Add student
2. View all students
3. Search by roll number
4. Update student details
5. Delete student
6. Display total students
7. Exit

Records are stored in `students.json`, so changes remain available after the program exits.

## Challenges and Solutions

- **File data persistence:** used `open(..., "w")`, `"r"`, and `"a"` modes and JSON read/write functions.
- **Array calculations:** used NumPy methods such as `sum()`, `max()`, `min()`, and `mean()`.
- **Dataset inspection:** used Pandas `head()`, `tail()`, `info()`, `isnull()`, and `describe()`.
- **Duplicate roll numbers:** checked existing JSON records before adding a student.
- **Invalid input:** validated blank fields, numeric ages, menu choices, and missing records.

## Run the Programs

Run each script from its containing folder so relative file paths resolve correctly:

```bash
cd Day_2/File_Handling_Practice_Programs
python main.py

cd ../JSON_Practice_Programs
python main.py

cd ../Numpy_Practice_Programs
python main.py

cd ../Pandas_Practice_Programs
python main.py

cd ../Student_Performance_Analysis
python main.py

cd ../Student_Record_Management_System
python main.py
```
