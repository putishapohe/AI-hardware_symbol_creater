from ultralytics import YOLO

# Initialize a new YOLOv8 model from scratch (e.g., yolov8n.yaml)
# or load a pretrained model (recommended for better results)
model = YOLO('yolov8n.pt')

# Train the model using the dataset from Roboflow
# The dataset will be automatically downloaded to the 'datasets' directory
# relative to this script's location.
results = model.train(
    data='https://universe.roboflow.com/hku-uas-deprecated-sobt2/standard_object_shape/dataset/2',
    epochs=100,  # Number of training epochs
    imgsz=640,   # Image size for training
    project='E:/SelfProj/AI EDA/shape_detection_yolo/runs', # Save runs to a specific project directory
    name='shape_detection' # Name for the training run
)

# After training, the best model is saved as 'best.pt' in the run directory,
# e.g., 'E:/SelfProj/AI EDA/shape_detection_yolo/runs/shape_detection/weights/best.pt'
print(f"Training complete. Best model saved at {results.save_dir}/weights/best.pt")
