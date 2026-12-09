
from ultralytics import YOLOWorld
import gradio as gr
import cv2
import os
from pathlib import Path

# Find the Day_11 root folder
DAY11_DIR = Path(__file__).resolve().parents[1]

# Store CLIP weights inside Day_11
CLIP_DIR = DAY11_DIR / "weights" / "clip"
CLIP_DIR.mkdir(parents=True, exist_ok=True)

os.environ["CLIP_CACHE_DIR"] = str(CLIP_DIR)

# Load YOLO-World pretrained model
model = YOLOWorld("yolov8s-worldv2.pt")

# Define objects to detect
classes = [
    "car",
    "truck",
    "bus",
    "motorcycle",
    "scooter",
    "bicycle",
    "airplane",
    "helicopter",
    "person",
    "traffic light",
    "train",
    "boat"
]

model.set_classes(classes)

print("YOLO-World loaded successfully!")

# Object detection function
def detect_objects(image):

    if image is None:
        return None, "Please upload an image."

    # Convert RGB to BGR
    image_bgr = cv2.cvtColor(image, cv2.COLOR_RGB2BGR)

    # Detect objects using YOLO-World
    results = model.predict(
        source=image_bgr,
        conf=0.15,
        verbose=False
    )

    result = results[0]

    # Draw bounding boxes
    annotated_image = result.plot()

    # Convert BGR to RGB
    annotated_image = cv2.cvtColor(
        annotated_image,
        cv2.COLOR_BGR2RGB
    )

    if len(result.boxes) == 0:
        return annotated_image, "No objects detected."

    detections = []

    for box in result.boxes:

        class_id = int(box.cls[0])
        class_name = model.names[class_id]
        confidence = float(box.conf[0])

        detections.append(
            f"{class_name} - Confidence: {confidence:.2%}"
        )

    return annotated_image, "\n".join(detections)



# Create Gradio interface
demo = gr.Interface(
    fn=detect_objects,

    inputs=gr.Image(
        type="numpy",
        label="Upload an Image"
    ),

    outputs=[
        gr.Image(
            type="numpy",
            label="Detection Result"
        ),
        gr.Textbox(
            label="Detected Objects",
            lines=8
        )
    ],

    title="Vehicle Detection using YOLO11",

    description="Upload an image to detect objects using a pretrained YOLO11 model."
)


# Launch application
if __name__ == "__main__":
    demo.launch()
