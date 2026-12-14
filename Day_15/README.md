# Day 15 – Shape Detection System

## Overview
Developed a Shape Detection System using Python, OpenCV, and Gradio. The application detects geometric shapes in uploaded images, identifies their types, draws contours and bounding boxes, and calculates the area and perimeter of each detected shape.

## Objectives
- Load and process images using OpenCV.
- Detect geometric shapes using contour detection.
- Identify shapes such as circles, triangles, squares, rectangles, and polygons.
- Draw contours and bounding boxes around detected shapes.
- Calculate the area and perimeter of each shape.
- Display detection results through a Gradio web interface.

## Technologies Used
- Python
- OpenCV
- NumPy
- Pandas
- Matplotlib
- Gradio

## Image Processing Workflow
1. Load the input image.
2. Convert the image from BGR to HSV color space.
3. Apply HSV thresholding to create a binary mask.
4. Remove noise using morphological opening.
5. Detect contours using `cv2.findContours()`.
6. Calculate area using `cv2.contourArea()`.
7. Calculate perimeter using `cv2.arcLength()`.
8. Approximate contours using `cv2.approxPolyDP()`.
9. Classify shapes based on corners, aspect ratio, and circularity.
10. Draw contours, bounding boxes, and shape labels.
11. Display area and perimeter in a results table.

## Project Structure
```text
Day_15/
│
├── input_images/
│   └── Sample shape images
│
├── outputs/
│   └── Detection results
│
├── shape_detection.ipynb
├── app.py
└── README.md
```

## Installation

Install the required libraries:

```bash
pip install opencv-python numpy matplotlib pandas gradio
```

## Run the Application

```bash
python app.py
```

Open the local Gradio URL displayed in the terminal, usually:

```text
http://127.0.0.1:7860
```

## Application Features
- Image upload through Gradio.
- Automatic shape detection.
- Shape classification.
- Contour and bounding-box visualization.
- Individual object labels.
- Area and perimeter calculations.
- Results displayed in a table.

## Learning Outcomes
- Understanding contour detection in OpenCV.
- Working with HSV color spaces and thresholding.
- Applying morphological operations for noise removal.
- Understanding contour approximation and shape classification.
- Calculating geometric properties of detected objects.
- Building an interactive computer vision application using Gradio.

## Status
Completed – OpenCV-based Shape Detection System with a Gradio interface.
