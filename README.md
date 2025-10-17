# ESP32 Face Recognition System

A Flask-based face recognition system that receives images from ESP32, detects faces using OpenCV, identifies persons using a TensorFlow model, and logs results to CSV.

## Features

- 🎥 **ESP32 Integration**: Dedicated endpoint for receiving images from ESP32 camera
- 👤 **Face Detection**: Fast face detection using OpenCV Haar Cascade
- 🤖 **AI Recognition**: Person identification using TensorFlow/Teachable Machine model
- 🖼️ **Visual Output**: Automatically draws bounding boxes and labels on detected faces
- 📊 **CSV Logging**: Saves all detections with timestamps and confidence scores
- 🌐 **Web Interface**: Real-time testing and monitoring dashboard

## Architecture

```
ESP32 Camera → POST /esp32 → Face Detection (OpenCV) → 
Classification (TensorFlow) → Draw Boxes → Save Image + CSV Log
```

## Installation

### 1. Install Dependencies

Using pip:
```bash
pip install -r requirements.txt
```

Using uv (recommended):
```bash
uv pip install -r requirements.txt
```

### 2. Prepare Your Model

Place your TensorFlow/Teachable Machine model in the `my_model/` directory:
```
my_model/
  ├── model.json (or saved_model.pb)
  ├── metadata.json
  └── weights.bin (or variables/)
```

**Note**: If using Teachable Machine, export as "TensorFlow" format and extract here.

### 3. Run the Server

```bash
python app.py
```

The server will start on `http://0.0.0.0:5000`

## Usage

### Web Interface

1. Open `http://localhost:5000` in your browser
2. Upload test images via drag-and-drop or file selector
3. View processed images with bounding boxes
4. Monitor recent detections in the log

### ESP32 Integration

#### Endpoint
```
POST http://your-server-ip:5000/esp32
Content-Type: multipart/form-data
Field name: image
```

#### Response Format
```json
{
  "success": true,
  "timestamp": "2025-10-17 14:30:45",
  "detections": [
    {
      "name": "John Doe",
      "confidence": "87.5%"
    }
  ],
  "num_detections": 1,
  "original_image": "images/received/esp32_20251017_143045_123456.jpg",
  "processed_image": "images/processed/processed_20251017_143045_123456.jpg"
}
```

## ESP32 Example Code

### Arduino ESP32-CAM

```cpp
#include <WiFi.h>
#include <HTTPClient.h>
#include "esp_camera.h"

const char* ssid = "YOUR_WIFI_SSID";
const char* password = "YOUR_WIFI_PASSWORD";
const char* serverUrl = "http://192.168.1.100:5000/esp32";

void setup() {
  Serial.begin(115200);
  
  // Connect to WiFi
  WiFi.begin(ssid, password);
  while (WiFi.status() != WL_CONNECTED) {
    delay(500);
    Serial.print(".");
  }
  Serial.println("\nWiFi connected");
  
  // Initialize camera
  camera_config_t config;
  config.ledc_channel = LEDC_CHANNEL_0;
  config.ledc_timer = LEDC_TIMER_0;
  config.pin_d0 = Y2_GPIO_NUM;
  config.pin_d1 = Y3_GPIO_NUM;
  config.pin_d2 = Y4_GPIO_NUM;
  config.pin_d3 = Y5_GPIO_NUM;
  config.pin_d4 = Y6_GPIO_NUM;
  config.pin_d5 = Y7_GPIO_NUM;
  config.pin_d6 = Y8_GPIO_NUM;
  config.pin_d7 = Y9_GPIO_NUM;
  config.pin_xclk = XCLK_GPIO_NUM;
  config.pin_pclk = PCLK_GPIO_NUM;
  config.pin_vsync = VSYNC_GPIO_NUM;
  config.pin_href = HREF_GPIO_NUM;
  config.pin_sscb_sda = SIOD_GPIO_NUM;
  config.pin_sscb_scl = SIOC_GPIO_NUM;
  config.pin_pwdn = PWDN_GPIO_NUM;
  config.pin_reset = RESET_GPIO_NUM;
  config.xclk_freq_hz = 20000000;
  config.pixel_format = PIXFORMAT_JPEG;
  config.frame_size = FRAMESIZE_VGA;
  config.jpeg_quality = 10;
  config.fb_count = 1;
  
  esp_camera_init(&config);
}

void loop() {
  // Capture photo
  camera_fb_t * fb = esp_camera_fb_get();
  if (!fb) {
    Serial.println("Camera capture failed");
    return;
  }
  
  // Send to server
  HTTPClient http;
  http.begin(serverUrl);
  
  String boundary = "----WebKitFormBoundary7MA4YWxkTrZu0gW";
  http.addHeader("Content-Type", "multipart/form-data; boundary=" + boundary);
  
  String head = "--" + boundary + "\r\n";
  head += "Content-Disposition: form-data; name=\"image\"; filename=\"esp32.jpg\"\r\n";
  head += "Content-Type: image/jpeg\r\n\r\n";
  
  String tail = "\r\n--" + boundary + "--\r\n";
  
  uint32_t totalLen = head.length() + fb->len + tail.length();
  
  uint8_t *payload = (uint8_t*)malloc(totalLen);
  memcpy(payload, head.c_str(), head.length());
  memcpy(payload + head.length(), fb->buf, fb->len);
  memcpy(payload + head.length() + fb->len, tail.c_str(), tail.length());
  
  int httpResponseCode = http.POST(payload, totalLen);
  
  if (httpResponseCode > 0) {
    String response = http.getString();
    Serial.println("Response: " + response);
  } else {
    Serial.println("Error: " + String(httpResponseCode));
  }
  
  free(payload);
  esp_camera_fb_return(fb);
  http.end();
  
  delay(5000); // Wait 5 seconds before next capture
}
```

## File Structure

```
infineon-flask/
├── app.py                 # Main Flask application
├── requirements.txt       # Python dependencies
├── detections.csv        # Detection logs (auto-created)
├── my_model/             # TensorFlow model directory
│   ├── model.json
│   ├── metadata.json
│   └── weights.bin
├── images/
│   ├── received/         # Original images from ESP32
│   └── processed/        # Annotated output images
└── templates/
    └── index.html        # Web interface
```

## API Endpoints

### POST /esp32
Receive and process image from ESP32
- **Body**: `multipart/form-data` with `image` field
- **Returns**: Detection results and image paths

### POST /api/test-upload
Test endpoint for web interface (same as /esp32)

### GET /api/detections
Get recent detection logs
- **Returns**: JSON array of recent detections

## CSV Log Format

The `detections.csv` file contains:
- `timestamp`: Detection time
- `person_name`: Identified person
- `confidence`: Model confidence score (0-1)
- `image_path`: Original image location
- `processed_image_path`: Annotated image location

## Configuration

Edit these variables in `app.py`:

```python
UPLOAD_FOLDER = 'images/received'      # Received images directory
PROCESSED_FOLDER = 'images/processed'  # Processed images directory
MODEL_PATH = 'my_model'                # TensorFlow model path
CSV_FILE = 'detections.csv'            # Detection log file
```

Confidence threshold (line 109):
```python
if confidence > 0.5:  # Adjust threshold (0.0 - 1.0)
```

## Training Your Model

### Using Teachable Machine (Easiest)

1. Visit [Teachable Machine](https://teachablemachine.withgoogle.com/train/image)
2. Create image classes for each person
3. Upload training images (20+ per person recommended)
4. Train the model
5. Export as "TensorFlow" format
6. Extract and place in `my_model/` directory

### Custom TensorFlow Model

Ensure your model:
- Accepts input shape `(224, 224, 3)` or modify `preprocess_face_for_model()`
- Outputs class probabilities
- Includes `metadata.json` with labels array

## Troubleshooting

### Model Not Loading
- Check `my_model/` directory contains all required files
- Verify TensorFlow version compatibility
- Check console for error messages

### No Faces Detected
- Ensure good lighting in images
- Faces should be frontal and clear
- Adjust Haar Cascade parameters in `detect_faces()` function

### Low Confidence Scores
- Retrain model with more/better images
- Adjust confidence threshold
- Ensure consistent lighting conditions

### ESP32 Connection Issues
- Verify server IP address is correct
- Check firewall settings
- Ensure both devices on same network
- Test endpoint with web interface first

## Performance Tips

1. **Face Detection**: Using Haar Cascade for speed. For better accuracy, switch to DNN-based detection
2. **Model Size**: Smaller models = faster inference. Consider MobileNet architecture
3. **Image Resolution**: ESP32 should send 640x480 or smaller for best performance
4. **Batch Processing**: Current implementation processes one face at a time

## License

This project is free to use and modify for personal and commercial purposes.

## Credits

- Face detection: OpenCV Haar Cascade
- Face recognition: TensorFlow
- Web framework: Flask

