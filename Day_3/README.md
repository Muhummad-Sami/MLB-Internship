# ML Bench Internship - Day 3

## Overview

Day 3 focused on cleaning a student performance dataset, transforming data for analysis, generating visualizations, and presenting a concise performance dashboard.

## Objectives

- Inspect and understand the raw dataset
- Identify missing and duplicate values
- Clean invalid values and inconsistent formats
- Create derived average and performance fields
- Visualize score distributions and relationships
- Summarize overall class performance

## Dataset

The raw dataset is `student_performance.csv` and contains 150 rows and the following fields:

- Student ID
- Student Name
- Study Hours
- Attendance
- Python Marks
- Machine Learning Marks
- Database Marks

The cleaned output is `cleaned_student_performance.csv`. It contains 144 records with standardized columns and the derived fields `Average_Score` and `Performance`.

## Tasks and Outputs

### 1. Data Cleaning

`Data_Cleaning_Scripts/Data_cleaning.ipynb`:

- Loads the raw CSV with Pandas
- Displays dataset structure and descriptive statistics
- Checks for missing and duplicate values
- Drops rows with missing database marks
- Fills remaining numeric missing values with column medians
- Removes duplicate records
- Renames columns for consistent naming
- Converts attendance and subject scores to integer values
- Calculates the average of Python, Machine Learning, and Database scores
- Creates performance categories:
  - Excellent: 90 or above
  - Good: 80 to 89.99
  - Average: 70 to 79.99
  - Needs Improvement: below 70
- Sorts records by average score
- Corrects an invalid Python score
- Saves `cleaned_student_performance.csv`

### 2. Data Visualization

`Data_Visualization_Scripts/Data_analysis.ipynb` loads the cleaned dataset and creates five charts in `Generated_Charts_PNG/`:

- Top 30 students by average score
- Distribution of average scores
- Python versus Machine Learning scores
- Performance category distribution
- Boxplot of scores by subject

Matplotlib and Seaborn are used for plotting.

### 3. Student Performance Dashboard

`Student_Performance_Dashboard/Student_Dashbord.ipynb` displays:

- Total number of students
- Average mark for each subject
- Top five performing students
- Students who need improvement
- Subject with the highest class average

## Tools and Libraries

- Python
- Pandas
- NumPy
- Matplotlib
- Seaborn
- Jupyter Notebook

## Challenges and Solutions

- **Missing values:** database marks were removed when required, while remaining numeric values were filled with median values.
- **Duplicate records:** duplicate rows were removed and verified.
- **Inconsistent column names:** columns were renamed to use underscore-based identifiers.
- **Mixed data types:** attendance and subject score columns were converted to integers.
- **Invalid score:** a Python score of 250 was corrected to 25.
- **Derived performance labels:** average scores were categorized using clear score thresholds.

## How to Use

Open and run the notebooks in order:

1. `Data_Cleaning_Scripts/Data_cleaning.ipynb`
2. `Data_Visualization_Scripts/Data_analysis.ipynb`
3. `Student_Performance_Dashboard/Student_Dashbord.ipynb`
