# ML Bench Internship - Day 6

## Overview

Day 6 applied classification techniques to the Scikit-learn Breast Cancer Wisconsin dataset. The work covered data exploration, a baseline Logistic Regression pipeline, hyperparameter tuning, and a final prediction pipeline focused on detecting malignant cases.

## Notebooks

- `Dataset Exploration Script/Dataset_Exploration.ipynb` explores the dataset, its features, target classes, and distributions.
- `Baseline Model Script/Baseline_Model.ipynb` splits the data with stratification and trains a baseline pipeline using `StandardScaler` and Logistic Regression.
- `Hyperparameter Tuning Script/Hyperparameter_Tuning.ipynb` uses `GridSearchCV` to tune the Logistic Regression pipeline and assess classification performance.
- `Final Prediction Pipeline/Prediction_pipelines.ipynb` assembles a tuned pipeline and reports the best parameters and recall for the malignant class.

## Evaluation and Outputs

The notebooks review accuracy, precision, recall, F1-score, classification reports, and confusion matrices. Tuning uses malignant-class recall (label `0`) as the selection metric, emphasizing identification of malignant cases.

Generated visualizations include baseline and tuned confusion matrices and a baseline-versus-tuned performance comparison.

## Tools and Concepts

- Python, Pandas, NumPy, Matplotlib, and Seaborn
- Scikit-learn dataset loading and exploratory analysis
- Stratified train/test splitting
- Preprocessing and modeling pipelines
- Logistic Regression and `GridSearchCV`
- Classification evaluation and model comparison
