# Day 9 – Fashion MNIST Image Classification Using CNN

## Project Overview

This project focuses on building a Convolutional Neural Network (CNN) using TensorFlow and Keras to classify clothing images from the Fashion MNIST dataset.

The model learns visual patterns from grayscale images and predicts their corresponding clothing categories. This project covers image preprocessing, CNN architecture, model training, prediction, and performance evaluation.

## Technologies Used

- Python
- TensorFlow / Keras
- NumPy
- Matplotlib
- Scikit-learn
- Fashion MNIST Dataset

## Dataset

The Fashion MNIST dataset is loaded directly from TensorFlow/Keras.

```python
from tensorflow.keras.datasets import fashion_mnist
```

Dataset details:

- Total images: 70,000
- Training images: 60,000
- Testing images: 10,000
- Image dimensions: 28 × 28 pixels
- Image format: Grayscale
- Number of classes: 10

### Clothing Categories

1. T-shirt/top
2. Trouser
3. Pullover
4. Dress
5. Coat
6. Sandal
7. Shirt
8. Sneaker
9. Bag
10. Ankle boot

## Why CNN Instead of ANN?

Convolutional Neural Networks are particularly suitable for image classification because they automatically extract spatial features such as edges, shapes, and textures.

A traditional Artificial Neural Network generally requires images to be flattened into one-dimensional vectors, which can lose their spatial structure.

CNNs preserve image structure through convolution and pooling operations, making them more effective for computer vision tasks.

## CNN Architecture

The model uses the following architecture:

| Layer | Configuration | Purpose |
|---|---|---|
| Input | 28 × 28 × 1 | Accepts grayscale images |
| Conv2D | 32 filters, 3 × 3, ReLU | Extracts image features |
| MaxPooling2D | 2 × 2 | Reduces feature-map dimensions |
| Flatten | — | Converts feature maps into a vector |
| Dense | 128 neurons, ReLU | Learns classification patterns |
| Output Dense | 10 neurons, Softmax | Predicts clothing categories |

### Purpose of Convolution and Pooling

**Convolution Layer:** Applies filters to images to detect important visual patterns such as edges, textures, and shapes.

**Pooling Layer:** Reduces the spatial dimensions of feature maps while retaining important information. This reduces computational complexity.

**Flatten Layer:** Converts extracted feature maps into a one-dimensional vector for classification.

**Dense Layer:** Learns relationships between extracted features and clothing categories.

**Softmax Output:** Produces probabilities for all 10 clothing categories.

## Data Preprocessing

The following preprocessing operations were performed:

1. Loaded the Fashion MNIST dataset.
2. Displayed sample images with their actual labels.
3. Normalized pixel values from 0–255 to 0–1.
4. Added a channel dimension to the grayscale images for CNN input.

## Model Training

The CNN was compiled using:

- Optimizer: Adam
- Loss Function: Sparse Categorical Crossentropy
- Evaluation Metric: Accuracy
- Epochs: 5
- Batch Size: 64
- Validation Split: 10%

The model was trained using the training dataset, while validation data was used to monitor performance during training.

## Model Evaluation

The trained model was evaluated using the separate test dataset.

The following metrics were recorded:

| Metric | Result |
|---|---|
| Training Accuracy | [Add your result]% |
| Test Accuracy | [Add your result]% |
| Training Loss | [Add your result] |
| Test Loss | [Add your result] |

### Training and Validation Accuracy

The accuracy graph shows how the model's training and validation accuracy changed across epochs.

![Accuracy Curve](outputs/accuracy_curve.png)

### Training and Validation Loss

The loss graph shows how the model's training and validation errors changed across epochs.

![Loss Curve](outputs/loss_curve.png)

### Confusion Matrix

The confusion matrix compares actual clothing categories with the categories predicted by the CNN. Its diagonal represents correct classifications, while the other cells show misclassifications.

![Confusion Matrix](outputs/confusion_matrix.png)

## Sample Predictions

The trained model predicts clothing categories for unseen test images. Predicted labels are compared with their actual labels.

![Sample Predictions](outputs/sample_predictions.png)

## Correct and Incorrect Classifications

The project also examines individual prediction results by displaying:

- 10 correctly classified images.
- 10 incorrectly classified images.

Each image includes its predicted clothing category and actual category.

### Correct Predictions

![Correct Predictions](outputs/correct_predictions.png)

### Incorrect Predictions

![Incorrect Predictions](outputs/incorrect_predictions.png)

## Challenges Faced and Solutions

| Challenge | Solution |
|---|---|
| Understanding CNN input dimensions | Added a channel dimension using `np.expand_dims()` |
| Preparing image pixel values | Normalized pixel values by dividing by 255 |
| Understanding convolution and pooling | Studied how filters extract features and pooling reduces dimensions |
| Converting prediction scores into class labels | Used `np.argmax()` |
| Evaluating classification performance | Used accuracy, loss, and a confusion matrix |
| Understanding model generalization | Compared training and validation performance |

## Training and Testing Demonstration

A short screen recording demonstrating dataset loading, preprocessing, CNN architecture, model training, evaluation, and predictions is included below.

**Video:** `training_demo.mp4`

## Learning Outcomes

Through this project, I learned how to:

- Understand the fundamentals of Convolutional Neural Networks.
- Load and preprocess image datasets using TensorFlow/Keras.
- Build and train a CNN for image classification.
- Understand convolution, pooling, flattening, and dense layers.
- Evaluate model performance using accuracy and loss.
- Visualize training and validation accuracy.
- Interpret a confusion matrix.
- Analyze correct and incorrect model predictions.

## Conclusion

This project provided practical experience in Deep Learning and Computer Vision by implementing a CNN-based image classifier using Fashion MNIST.

It helped develop an understanding of how CNNs extract visual features and classify images, providing a foundation for more advanced topics such as transfer learning, object detection, and real-world computer vision applications.

---

**Internship:** MLB Internship  
**Task:** Day 9 – Convolutional Neural Networks (CNN)  
**Repository:** [MLB-Internship](https://github.com/Muhummad-Sami/MLB-Internship)