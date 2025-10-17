import os
import cv2
import numpy as np
from flask import Flask, request, jsonify, render_template, send_from_directory
from datetime import datetime
import csv
import tensorflow as tf
from PIL import Image
import json

app = Flask(__name__)

# Configuration
UPLOAD_FOLDER = 'images/received'
PROCESSED_FOLDER = 'images/processed'
MODEL_PATH = 'my_model'
CSV_FILE = 'detections.csv'

os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(PROCESSED_FOLDER, exist_ok=True)

# Load TensorFlow model
model = None
class_names = []

def load_model():
    global model, class_names
    try:
        model = tf.keras.models.load_model(MODEL_PATH)
        
        # Load metadata for class names
        metadata_path = os.path.join(MODEL_PATH, 'metadata.json')
        if os.path.exists(metadata_path):
            with open(metadata_path, 'r') as f:
                metadata = json.load(f)
                class_names = metadata.get('labels', [])
        
        print(f"Model loaded successfully with {len(class_names)} classes")
        return True
    except Exception as e:
        print(f"Error loading model: {e}")
        return False

# Initialize CSV file
def init_csv():
    if not os.path.exists(CSV_FILE):
        with open(CSV_FILE, 'w', newline='') as f:
            writer = csv.writer(f)
            writer.writerow(['timestamp', 'person_name', 'confidence', 'image_path', 'processed_image_path'])

init_csv()

# Load Haar Cascade for face detection (faster than YOLO for simple face detection)
face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')

def detect_faces(image):
    """Detect faces using OpenCV Haar Cascade"""
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    faces = face_cascade.detectMultiScale(gray, scaleFactor=1.1, minNeighbors=5, minSize=(30, 30))
    return faces

def preprocess_face_for_model(face_img):
    """Preprocess face image for TensorFlow model"""
    # Resize to model input size (typically 224x224 for Teachable Machine)
    target_size = (224, 224)
    face_img = cv2.resize(face_img, target_size)
    
    # Convert BGR to RGB
    face_img = cv2.cvtColor(face_img, cv2.COLOR_BGR2RGB)
    
    # Normalize to [0, 1]
    face_img = face_img.astype(np.float32) / 255.0
    
    # Add batch dimension
    face_img = np.expand_dims(face_img, axis=0)
    
    return face_img

def classify_face(face_img):
    """Classify face using TensorFlow model"""
    if model is None:
        return "Unknown", 0.0
    
    try:
        preprocessed = preprocess_face_for_model(face_img)
        predictions = model.predict(preprocessed, verbose=0)
        
        # Get the class with highest probability
        class_idx = np.argmax(predictions[0])
        confidence = float(predictions[0][class_idx])
        
        if class_names and class_idx < len(class_names):
            person_name = class_names[class_idx]
        else:
            person_name = f"Class_{class_idx}"
        
        return person_name, confidence
    except Exception as e:
        print(f"Error in classification: {e}")
        return "Unknown", 0.0

def process_image(image_path):
    """Main processing pipeline"""
    # Read image
    img = cv2.imread(image_path)
    if img is None:
        return None, []
    
    # Detect faces
    faces = detect_faces(img)
    
    detections = []
    
    # Process each detected face
    for (x, y, w, h) in faces:
        # Extract face region
        face_img = img[y:y+h, x:x+w]
        
        # Classify face
        person_name, confidence = classify_face(face_img)
        
        # Only process if confidence is above threshold
        if confidence > 0.5:
            # Draw rectangle around face
            cv2.rectangle(img, (x, y), (x+w, y+h), (0, 255, 0), 2)
            
            # Draw label background
            label = f"{person_name}: {confidence*100:.1f}%"
            (label_width, label_height), baseline = cv2.getTextSize(
                label, cv2.FONT_HERSHEY_SIMPLEX, 0.6, 2
            )
            cv2.rectangle(img, (x, y - label_height - 10), 
                         (x + label_width, y), (0, 255, 0), cv2.FILLED)
            
            # Draw label text
            cv2.putText(img, label, (x, y - 5), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 0), 2)
            
            detections.append({
                'name': person_name,
                'confidence': confidence,
                'bbox': (x, y, w, h)
            })
    
    # Save processed image
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S_%f')
    processed_path = os.path.join(PROCESSED_FOLDER, f'processed_{timestamp}.jpg')
    cv2.imwrite(processed_path, img)
    
    return processed_path, detections

def log_to_csv(timestamp, person_name, confidence, image_path, processed_path):
    """Log detection to CSV file"""
    with open(CSV_FILE, 'a', newline='') as f:
        writer = csv.writer(f)
        writer.writerow([timestamp, person_name, confidence, image_path, processed_path])

@app.route('/')
def index():
    """Serve the web interface"""
    return render_template('index.html')

@app.route('/my_model/<path:filename>')
def serve_model(filename):
    """Serve model files"""
    return send_from_directory('my_model', filename)

@app.route('/esp32', methods=['POST'])
def esp32_endpoint():
    """Endpoint for ESP32 to upload images"""
    try:
        # Check if image is in request
        if 'image' not in request.files:
            return jsonify({'error': 'No image provided'}), 400
        
        file = request.files['image']
        
        if file.filename == '':
            return jsonify({'error': 'Empty filename'}), 400
        
        # Save received image
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S_%f')
        filename = f'esp32_{timestamp}.jpg'
        image_path = os.path.join(UPLOAD_FOLDER, filename)
        file.save(image_path)
        
        # Process image
        processed_path, detections = process_image(image_path)
        
        if processed_path is None:
            return jsonify({'error': 'Failed to process image'}), 500
        
        # Log detections to CSV
        timestamp_str = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        for detection in detections:
            log_to_csv(
                timestamp_str,
                detection['name'],
                detection['confidence'],
                image_path,
                processed_path
            )
        
        # Prepare response
        response = {
            'success': True,
            'timestamp': timestamp_str,
            'detections': [
                {
                    'name': d['name'],
                    'confidence': f"{d['confidence']*100:.1f}%"
                } for d in detections
            ],
            'num_detections': len(detections),
            'original_image': image_path,
            'processed_image': processed_path
        }
        
        return jsonify(response), 200
        
    except Exception as e:
        print(f"Error in ESP32 endpoint: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/test-upload', methods=['POST'])
def test_upload():
    """Test endpoint for web interface uploads"""
    return esp32_endpoint()

@app.route('/api/detections', methods=['GET'])
def get_detections():
    """Get recent detections from CSV"""
    try:
        detections = []
        if os.path.exists(CSV_FILE):
            with open(CSV_FILE, 'r') as f:
                reader = csv.DictReader(f)
                detections = list(reader)
        
        # Return last 20 detections
        return jsonify(detections[-20:][::-1]), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/images/<folder>/<filename>')
def serve_image(folder, filename):
    """Serve processed/received images"""
    return send_from_directory(f'images/{folder}', filename)

if __name__ == '__main__':
    print("Loading TensorFlow model...")
    load_model()
    print("Starting Flask server...")
    app.run(host='0.0.0.0', port=5000, debug=True)
