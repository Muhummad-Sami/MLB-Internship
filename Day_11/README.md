# ML Bench Internship - Day 11

## Overview

Day 11 explored object detection with pretrained Ultralytics YOLO models. Practice notebooks run inference on individual and multiple images, inspect detections, and visualize bounding boxes. The mini-project packages object detection in a Gradio app.

## Practice Notebooks

- `YOLO Practice Script/Practice_1.ipynb` loads YOLO11 Nano, detects objects in sample images, displays annotated results, and reports object labels, confidence scores, and bounding-box coordinates.
- `YOLO Practice Script/Practice_2.ipynb` runs detection on a folder of images and saves the annotated outputs.

## Mini-Project

`mini_project/Object_Detection_model.ipynb` explores object detection on project images and compares detections at different confidence thresholds. The accompanying `mini_project/app.py` uses YOLO-World with a Gradio interface to detect selected object classes in user-provided images. A dataset and configuration are included in `mini_project/dataset/`.

## Tools and Concepts

- Python, Ultralytics, OpenCV, Matplotlib, and Gradio
- YOLO11 Nano and YOLO-World pretrained models
- Object labels, confidence scores, and bounding boxes
- Image and folder inference
- Confidence thresholds and visualizing detections
- Interactive image processing with a Gradio application
