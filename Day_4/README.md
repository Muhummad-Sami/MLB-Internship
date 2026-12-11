# ML Bench Internship - Day 4

## Overview

Day 4 focused on preparing student performance data for machine learning and building a Linear Regression model to predict each student's average score.

## Objectives

- Load and review the cleaned student dataset
- Handle invalid values
- Recalculate the average score
- Encode categorical performance values
- Split data into training and testing sets
- Standardize feature values
- Train a Linear Regression model
- Predict student scores and evaluate model quality

## Dataset

The project uses `cleaned_students.csv`, located in `Data Preprocessing Script/`. The dataset contains 144 records and includes study hours, attendance, subject scores, average score, and one-hot encoded performance categories.

The main preprocessing notebook also uses `cleaned_student_performance.csv` from the Day 4 project directory.

## Tasks and Outputs

### 1. Data Preprocessing

`Data Preprocessing Script/Preprocessing.ipynb`:

- Loads `cleaned_student_performance.csv`
- Replaces an invalid Python score of 250 with 25
- Recalculates `Average_Score` from Python, Machine Learning, and Database scores
- One-hot encodes the `Performance` column
- Removes the original target-encoding category as a baseline
- Defines `Study_Hours` and `Attendance` as input features
- Defines `Average_Score` as the target variable
- Splits the data into 80% training and 20% testing sets
- Applies `StandardScaler` to training and testing features
- Trains a Linear Regression model
- Generates predictions
- Saves the prepared data to `cleaned_students.csv`

### 2. Score Prediction Model

`Student Score Prediction Project/Score_predictor_ML_Model.ipynb`:

- Loads `cleaned_students.csv`
- Uses study hours and attendance as independent variables
- Uses average score as the dependent variable
- Splits the data using an 80/20 ratio
- Uses a fixed random state for reproducible results
- Standardizes features with `StandardScaler`
- Trains `LinearRegression`
- Displays actual and predicted scores
- Calculates:
  - Mean Absolute Error (MAE)
  - Mean Squared Error (MSE)
  - R-squared (R2)
- Creates an actual-versus-predicted scatter plot

## Tools and Libraries

- Python
- Pandas
- NumPy
- Scikit-learn
- Matplotlib
- Jupyter Notebook

## Machine Learning Workflow

```text
Cleaned Dataset
      |
      v
Feature Selection
  - Study Hours
  - Attendance
      |
      v
Feature Scaling
      |
      v
Train/Test Split
      |
      v
Linear Regression
      |
      v
Score Predictions and Evaluation
```

## Challenges and Solutions

- **Categorical performance values:** converted them into numeric columns with one-hot encoding.
- **Different feature scales:** standardized study hours and attendance using `StandardScaler`.
- **Invalid scores:** corrected a Python score of 250 before model training.
- **Data leakage risk:** created the training and testing split before fitting the scaler.
- **Reproducibility:** used `random_state=42` and displayed actual-versus-predicted results for verification.

## How to Use

Run the notebooks in this order:

1. `Data Preprocessing Script/Preprocessing.ipynb`
2. `Student Score Prediction Project/Score_predictor_ML_Model.ipynb`
