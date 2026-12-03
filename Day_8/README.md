# ML Bench Internship - Day 8

## Overview

Day 8 introduced TensorFlow and Keras for building artificial neural networks (ANNs). The work included verifying the TensorFlow/Keras environment, creating a small example ANN, and building a complete image-classification model using the Fashion MNIST dataset.

## What I Learned Today

### TensorFlow and Keras Basics

- Imported TensorFlow and Keras.
- Verified the installed TensorFlow and Keras versions.
- Created models using `keras.Sequential`.
- Used `Dense` layers for fully connected neural networks.
- Used `ReLU` for hidden-layer activation and `Softmax` for multi-class classification output.
- Used `model.summary()` to inspect a model's layers and trainable parameters.

### Artificial Neural Networks

- Understood the role of input, hidden, and output layers.
- Practiced creating a simple 4-input, 8-neuron hidden-layer, 3-output ANN.
- Learned how parameter counts are calculated for dense layers.
- Built a separate Fashion MNIST classifier that converts 28 x 28 images into a 784-value vector.

### Image Classification Workflow

- Loaded the Fashion MNIST training and test datasets.
- Identified the 10 clothing categories used for classification.
- Built, compiled, trained, evaluated, and saved a Keras model.
- Used training history to visualize accuracy.
- Generated predictions for sample test images.

## Day 8 Files

### TensorFlow Practice

[TensorFlow Practice Scripts/TansorFlow.ipynb](TensorFlow%20Practice%20Scripts/TansorFlow.ipynb) imports TensorFlow and Keras and prints their installed versions.

### ANN Model Practice

[ANN Model Script/ANN_Model.ipynb](ANN%20Model%20Script/ANN_Model.ipynb) creates a basic ANN with:

- 4 input features
- 1 hidden `Dense` layer with 8 neurons and ReLU activation
- 1 output `Dense` layer with 3 neurons and Softmax activation
- 67 trainable parameters

### Fashion MNIST Mini-Project

[Mini Project Notebook or Python Script/ANN_model.ipynb](Mini%20Project%20Notebook%20or%20Python%20Script/ANN_model.ipynb) contains the complete classification project.

The model architecture is:

```text
Input: 28 x 28 Fashion MNIST image
Flatten: 784 values
Dense: 128 neurons with ReLU
Dense: 10 neurons with Softmax
```

The model summary shows:

- Flatten layer: 784 outputs
- Hidden dense layer: 128 neurons and 100,480 parameters
- Output dense layer: 10 neurons and 1,290 parameters
- Total parameters: 101,770

## Dataset

Fashion MNIST contains grayscale images of clothing and accessories.

Data split:

- Training images: 60,000
- Training labels: 60,000
- Test images: 10,000
- Test labels: 10,000
- Image size: 28 x 28 pixels

The 10 classes are:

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

## Model Configuration

- Optimizer: Adam
- Loss function: Sparse categorical cross-entropy
- Metric: Accuracy
- Epochs: 10
- Batch size: 32
- Validation split: 10%

## Training Results

The model improved during the 10 training epochs:

| Epoch | Training Accuracy | Validation Accuracy |
| --- | ---: | ---: |
| 1 | 68.74% | 71.47% |
| 5 | 82.65% | 81.13% |
| 10 | 84.69% | 83.72% |

The training accuracy graph is available in [training_accuracy.png](training_accuracy.png).

## Test Results

The trained model was evaluated on the 10,000 test images:

- Test loss: approximately `0.5277`
- Test accuracy: approximately `83.31%`

Ten sample test predictions were compared with their actual labels, and all examples displayed in the notebook were predicted correctly.

Example predictions included:

- Ankle boot
- Pullover
- Trouser
- Shirt
- Sandal
- Sneaker

The sample prediction visualization is available in [sample_predictions.png](sample_predictions.png).

## Saved Model

The trained Fashion MNIST model was saved as:

[fashion_mnist_ann.keras](Mini%20Project%20Notebook%20or%20Python%20Script/fashion_mnist_ann.keras)

This file can be loaded later with TensorFlow/Keras for inference or further training.

## Challenges Faced

### Working with Image Data

Fashion MNIST images are 28 x 28 matrices, while a dense network requires a flat input vector. The `Flatten` layer was used to transform each image into 784 values.

### Multi-Class Classification

The dataset has 10 possible output categories. The output layer therefore used 10 neurons with Softmax activation, and the loss function used integer labels directly.

### Understanding Model Parameters

The dense hidden layer includes weights and biases:

- Weights: `784 x 128 = 100,352`
- Biases: `128`
- Total parameters: `100,480`

The output dense layer includes:

- Weights: `128 x 10 = 1,280`
- Biases: `10`
- Total parameters: `1,290`

### Recording Training Progress

The model's training history stored accuracy and loss values for both the training and validation sets, allowing the training behavior to be plotted and compared.

## Skills and Concepts Applied

- TensorFlow and Keras setup
- Artificial neural network architecture
- Dense and Flatten layers
- ReLU and Softmax activations
- Adam optimizer
- Sparse categorical cross-entropy
- Fashion MNIST dataset loading
- Training and validation
- Test evaluation
- Accuracy visualization
- Prediction using `argmax`
- Saving trained Keras models

## Conclusion

Day 8 provided practical experience in building and training neural networks with TensorFlow and Keras. I created a basic ANN, inspected its parameters, and completed an end-to-end Fashion MNIST image classifier that reached approximately 83.31% test accuracy.
