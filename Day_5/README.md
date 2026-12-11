# ML Bench Internship - Day 5

## Overview

Day 5 introduced supervised classification with the Iris flower dataset. The task compared Logistic Regression and Decision Tree classifiers and used standard classification metrics and confusion matrices to review model performance.

## Dataset

`Iris.csv` contains measurements of iris flowers, including sepal length and width, petal length and width, and the flower species.

## Work Completed

In `Classification Practice Scripts/Iris_Classification_model.ipynb`, the workflow:

- Inspects the dataset, its shape, summary statistics, missing values, and species distribution
- Selects the four flower measurements as features and species as the target
- Splits the data into training and test sets, retaining 20% for testing
- Scales features with `StandardScaler` for Logistic Regression
- Trains and evaluates a Logistic Regression classifier
- Trains and evaluates a Decision Tree classifier
- Reports accuracy, precision, recall, F1-score, and classification reports
- Plots confusion matrices for both classifiers

The resulting confusion matrix images are `Confusion_matrix_of_LR.png` and `Confusion_matrix_of_DT.png`.

## Tools and Concepts

- Python, Pandas, Matplotlib, and Scikit-learn
- Supervised classification
- Train/test splitting and feature scaling
- Logistic Regression and Decision Trees
- Classification metrics and confusion matrix visualization
