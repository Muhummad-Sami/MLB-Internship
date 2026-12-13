# Day 14 – Edge Detection, Morphological Operations & Document Boundary Detection

## Overview

This project explores Edge Detection and Morphological Operations using Python and OpenCV. It also includes a Document Boundary Detection application built with Gradio.

The application processes uploaded document images, detects edges, applies morphological operations, finds contours, and highlights the largest detected contour.

## Technologies Used

- Python
- OpenCV
- NumPy
- Matplotlib
- Gradio
- Jupyter Notebook

## 1. Edge Detection

Edge detection is an image processing technique used to identify boundaries of objects by detecting sudden changes in image intensity.

### Techniques Implemented

**Sobel Operator**
- Detects intensity changes in horizontal and vertical directions.
- Uses first-order derivatives.
- Useful for identifying directional edges.

**Laplacian Operator**
- Uses second-order derivatives.
- Detects edges in multiple directions.
- Sensitive to noise, so smoothing is often applied before using it.

**Canny Edge Detection**
- Produces thin and well-defined edges.
- Uses Gaussian smoothing, gradient calculation, non-maximum suppression, double thresholding, and edge tracking by hysteresis.
- Used in this project for detecting document edges.

### Choosing Canny Thresholds

Two threshold values control edge detection:

- Lower threshold: identifies weak edges.
- Upper threshold: identifies strong edges.

The project initially uses `50` and `150` as the Canny thresholds.

## 2. Morphological Operations

Morphological operations modify image structures using a kernel. They are commonly applied to binary images.

The following seven operations were implemented:

| Operation | Description |
|---|---|
| Erosion | Shrinks white foreground regions and removes small details. |
| Dilation | Expands white foreground regions and connects nearby pixels. |
| Opening | Erosion followed by dilation; removes small white noise. |
| Closing | Dilation followed by erosion; fills small gaps and holes. |
| Morphological Gradient | Difference between dilation and erosion; highlights boundaries. |
| Top Hat | Difference between the original image and its opening; extracts small bright details. |
| Black Hat | Difference between closing and the original image; extracts small dark details. |

### Kernel Experiment

Different kernel sizes were tested:

- 3 × 3
- 5 × 5
- 7 × 7

A 5 × 5 kernel was used as the initial setting for morphological closing.

### Selected Technique

Morphological Closing was selected as the starting technique for document boundary processing because it can connect small gaps in detected edges.

## 3. Document Boundary Detection Tool

A Gradio application was developed to process uploaded document images.

### Processing Pipeline

1. Upload document image.
2. Convert RGB image to BGR for OpenCV processing.
3. Convert image to grayscale.
4. Apply Gaussian Blur.
5. Perform Canny Edge Detection.
6. Apply Morphological Closing.
7. Detect external contours.
8. Find the largest contour.
9. Draw the largest contour on the original image.
10. Display the processing results.

### Gradio Outputs

The application displays:

- Original Image
- Canny Edge Detection
- Morphological Closing
- Final Document Boundary

**Note:** The current implementation highlights the largest contour. It does not guarantee that the contour always represents the document boundary.

## 4. Project Structure

```text
Day-14/
│
├── Edge_Detection/
│   ├── edge_detection.ipynb
│   └── outputs/
│
├── Morphological_Operations/
│   ├── morphological_operations.ipynb
│   ├── input_images/
│   └── outputs/
│
├── Document_Boundary_Detection/
│   ├── app.py
│   ├── input_images/
│   └── outputs/
│       ├── original/
│       ├── edges/
│       ├── morphology/
│       └── final/
│
└── README.md
```

## 5. Dataset

A manually collected collection of document images was used for testing.

The images include different document conditions, such as:

- Straight document images.
- Tilted documents.
- Documents with shadows.
- Images with noise.
- Documents with uneven lighting.
- Slightly blurred document images.

## 6. Challenges

Some challenges encountered during implementation:

- Detecting clear edges in images with shadows.
- Reducing noise without removing important document edges.
- Connecting broken edges using morphological closing.
- Selecting suitable kernel sizes.
- Distinguishing document boundaries from background contours.

## 7. Installation

Install the required libraries:

```bash
pip install opencv-python numpy matplotlib gradio
```

## 8. Running the Application

Navigate to the `Document_Boundary_Detection` directory.

Run:

```bash
python app.py
```

Open the local Gradio URL displayed in the terminal to use the application.

## 9. Learning Outcomes

Through this project, I learned:

- Fundamentals of image edge detection.
- Differences between Sobel, Laplacian, and Canny operators.
- Implementation of seven morphological operations.
- Kernel size selection and experimentation.
- Contour detection using OpenCV.
- Building an interactive image processing application using Gradio.

---

**Project:** Day 14 – Machine Learning Internship  
**Domain:** Computer Vision / Image Processing  
**Primary Libraries:** OpenCV, NumPy, Matplotlib, Gradio
