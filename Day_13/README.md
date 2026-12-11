# Day 13 – Document Image Enhancement Using OpenCV

## Overview

On Day 13 of the Machine Learning Internship, I worked on a document image enhancement project using Python and OpenCV.

The main objective was to process document images, improve their readability, and correct tilted document perspectives.

## Objectives

The application aims to:

- Load document images.
- Detect document boundaries.
- Correct tilted document perspectives.
- Convert images into grayscale.
- Reduce image noise.
- Improve brightness and contrast.
- Sharpen document text and edges.
- Display and save enhanced document images.

## Technologies Used

- Python
- OpenCV
- NumPy
- Matplotlib
- Gradio
- Jupyter Notebook

## Concepts Covered

### 1. Image Loading and Displaying

Used `cv2.imread()` to load document images and Matplotlib to display them.

### 2. Edge Detection

Used Canny Edge Detection to identify edges and boundaries in document images.

```python
edges = cv2.Canny(gray, 50, 150)
```

### 3. Contour Detection

Used `cv2.findContours()` to identify object boundaries and explore automatic document boundary detection.

### 4. Perspective Transformation

Practiced:

- `cv2.getPerspectiveTransform()`
- `cv2.warpPerspective()`

These functions are used to transform a tilted document into a rectangular view.

### 5. Grayscale Conversion

Converted color document images into grayscale using:

```python
gray = cv2.cvtColor(image, cv2.COLOR_RGB2GRAY)
```

### 6. Noise Reduction

Applied Gaussian Blur to reduce unwanted image noise.

```python
denoised = cv2.GaussianBlur(gray, (5, 5), 0)
```

### 7. Brightness and Contrast Enhancement

Practiced adjusting image brightness and contrast using OpenCV.

### 8. Image Sharpening

Created and applied a sharpening kernel using `cv2.filter2D()` to improve text and edge clarity.

## Project Structure

```text
Day_13/
│
└── mini_project/
    │
    ├── input_images/
    │   ├── Document_1.jpg
    │   └── Document_2.jpg
    │
    ├── outputs/
    │
    └── Document_Image_Enhancement.ipynb
```

*The structure above represents the intended project organization; adjust filenames if yours differ.*

## Challenges Faced

- Automatic contour detection did not consistently identify the outer document boundaries.
- Perspective correction needs further improvement to straighten the documents correctly.
- Excessive brightness and contrast adjustment caused loss of visible document details.
- Enhancement parameters need careful tuning to preserve text readability.

## Learning Outcomes

- Learned how to load and process document images using OpenCV.
- Practiced Canny Edge Detection and contour detection.
- Understood the basics of perspective transformation.
- Learned grayscale conversion and Gaussian Blur.
- Practiced brightness, contrast, and sharpening techniques.
- Understood the importance of selecting appropriate image-processing parameters.

## Future Improvements

- Improve automatic document boundary detection.
- Implement reliable perspective correction.
- Optimize enhancement parameters to preserve document details.
- Complete the Gradio interface for uploading and processing documents.
- Test the application with a dataset containing at least 10 document images.

## Author

**Muhammad Sami Abid**

Machine Learning Internship – Day 13
