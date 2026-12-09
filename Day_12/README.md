# Day 12 – OpenCV Fundamentals & Basic Image Processing

## Project Overview
This project focuses on learning OpenCV fundamentals and implementing basic image processing operations using Python. All coding exercises are performed in Jupyter Notebook.

## Technologies Used
- Python
- OpenCV
- NumPy
- Matplotlib
- Gradio
- Jupyter Notebook

## BGR vs RGB

BGR and RGB are two different color channel arrangements.

- **BGR (Blue, Green, Red):** OpenCV uses BGR as its default color format when reading color images.
- **RGB (Red, Green, Blue):** Matplotlib and many other image libraries use RGB format.

The difference is the order of the color channels. When displaying an OpenCV image with Matplotlib, we convert BGR to RGB using:

```python
rgb_image = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
```

## Grayscale Images

A grayscale image contains different shades of gray instead of separate red, green, and blue color channels. Each pixel represents an intensity value between 0 (black) and 255 (white).

Grayscale images are used because:
- They reduce image data and complexity.
- They simplify image processing.
- They are useful for edge detection, thresholding, and feature extraction.
- They reduce computational requirements for many computer vision tasks.

OpenCV grayscale conversion:

```python
gray_image = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
```

## OpenCV Functions Used

| Function | Purpose |
|---|---|
| `cv2.imread()` | Reads an image |
| `cv2.imwrite()` | Saves an image |
| `cv2.cvtColor()` | Converts image color spaces |
| `cv2.resize()` | Resizes an image |
| `cv2.rotate()` | Rotates an image |
| `cv2.flip()` | Flips an image |
| `cv2.rectangle()` | Draws a rectangle |
| `cv2.circle()` | Draws a circle |
| `cv2.line()` | Draws a line |
| `cv2.polylines()` | Draws a polygon or connected lines |
| `cv2.putText()` | Adds text to an image |

Additional Python and NumPy functionality:
- `.shape` to get image dimensions and channels.
- NumPy slicing to crop image regions.
- `os` to create folders and manage output files.
- Matplotlib `plt.imshow()` to display images inside Jupyter Notebook.

## Challenges Faced and Solutions

### 1. OpenCV Image Display Issue
**Problem:** `cv2.imshow()` caused the Jupyter Notebook cell to keep running without displaying the image properly.

**Solution:** Used Matplotlib's `plt.imshow()` to display images directly inside the notebook. Converted BGR images to RGB before displaying them.

### 2. NameError in Image Processing Toolkit
**Problem:** The toolkit produced a `NameError` because the `display_image()` function was not defined before calling it.

**Solution:** Defined the reusable `display_image()` function before running the main toolkit function.

### 3. Image Path Management
**Problem:** Images need to be loaded from the correct project directory.

**Solution:** Organized sample images inside the `input_images` folder and used relative file paths.

## Mandatory Challenge

Five different images were selected:
1. Landscape
2. Person
3. Vehicle
4. Document
5. Object

The following operations are applied to each image:
- Grayscale conversion
- Resizing
- Cropping
- Rotation (90°, 180°, and 270°)
- Horizontal and vertical flipping
- Drawing rectangle, circle, line, and polygon
- Adding custom text

Each image's processed results are saved in a separate output folder to maintain an organized project structure.

## Expected Learning Outcomes

- Understand how images are represented in OpenCV.
- Understand BGR and RGB color spaces.
- Perform common image processing operations.
- Build a reusable image processing application.
- Organize code into clean and reusable functions.
- Process multiple images and save the results systematically.

## How to Run

1. Install dependencies:

```bash
pip install -r requirements.txt
```

2. Place the five sample images inside `input_images/`.
3. Open `OpenCV_Practice.ipynb` in Jupyter Notebook.
4. Execute the notebook cells in order.
5. Open `Image_Processing_Toolkit.ipynb` to run the toolkit.
6. Check the `output/` directory for processed images.