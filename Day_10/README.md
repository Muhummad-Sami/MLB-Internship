# ML Bench Internship - Day 10

## Overview

Day 10 focused on binary image classification with the Cats vs Dogs dataset and transfer learning. The notebooks use TensorFlow and TensorFlow Datasets with an ImageNet-pretrained MobileNetV2 model.

## Work Completed

- Loads Cats vs Dogs images using TensorFlow Datasets
- Splits examples into training and validation sets
- Resizes images to 224 x 224 and preprocesses pixel values for MobileNetV2
- Builds a classifier on the frozen MobileNetV2 feature extractor
- Adds pooling, dense, and dropout layers for the cat/dog prediction head
- Trains with binary cross-entropy and evaluates validation loss and accuracy
- Displays sample predictions and training metrics

## Notebooks and Outputs

- `Cats vs Dogs Classifier Script or Notebook/Cats_vs_Dogs_Classifiers.ipynb` practices loading and preprocessing the dataset for MobileNetV2.
- `Transfer Learning Practice Script/Transfer_learning.ipynb` demonstrates a pretrained MobileNetV2 transfer-learning classifier.
- `Mini_project/cats_dogs_classifier.ipynb` implements and evaluates the complete Cats vs Dogs classifier.
- Training graphs and sample prediction images are organized in `Training Accuracy & Loss Graphs/` and `Sample Prediction Images/`.

## Tools and Concepts

- Python, TensorFlow, TensorFlow Datasets, and Matplotlib
- Image resizing and model-specific preprocessing
- Transfer learning with a frozen pretrained CNN backbone
- Binary classification, validation, and prediction visualization
