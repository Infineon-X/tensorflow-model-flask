# Quick Start Guide

## 🚀 Getting Started in 3 Steps

### Step 1: Install Dependencies
```bash
./setup.sh
```

### Step 2: Add Your Model
Place your TensorFlow/Teachable Machine model in `my_model/`:
```
my_model/
  ├── model.json
  ├── metadata.json
  └── weights.bin
```

**Don't have a model?** Create one at [Teachable Machine](https://teachablemachine.withgoogle.com/)

### Step 3: Run the Server
```bash
./run.sh
```

Then open: **http://localhost:5000**

---

## 🎥 System Flow

```
ESP32 Camera
    ↓
    📸 Captures Image
    ↓
    🌐 POST /esp32
    ↓
Flask Server
    ↓
    💾 Save Image → images/received/
    ↓
    👁️ OpenCV Face Detection
    ↓
    🤖 TensorFlow Classification
    ↓
    🎨 Draw Bounding Boxes + Labels
    ↓
    💾 Save Processed → images/processed/
    ↓
    📊 Log to CSV → detections.csv
    ↓
    ✅ Return JSON Response
```

---

## 📡 ESP32 Setup

### 1. Hardware Required
- ESP32-CAM module (AI-Thinker)
- FTDI programmer or USB-to-Serial adapter
- 5V 2A power supply

### 2. Software Setup
1. Open `esp32_example.ino` in Arduino IDE
2. Install ESP32 board support:
   - File → Preferences → Additional Board Manager URLs
   - Add: `https://dl.espressif.com/dl/package_esp32_index.json`
   - Tools → Board → Boards Manager → Search "ESP32" → Install

3. Configure the code:
```cpp
const char* ssid = "YOUR_WIFI_SSID";
const char* password = "YOUR_WIFI_PASSWORD";
const char* serverUrl = "http://192.168.1.100:5000/esp32"; // Your PC's IP
```

4. Upload:
   - Select Board: **AI Thinker ESP32-CAM**
   - Connect GPIO 0 to GND (programming mode)
   - Upload sketch
   - Disconnect GPIO 0
   - Press Reset

### 3. Get Your Server IP
On your computer:
```bash
# macOS/Linux
ifconfig | grep "inet "

# Windows
ipconfig
```
Use this IP in the ESP32 code!

---

## 🧪 Testing

### Test the Server
```bash
python test_system.py
```

### Test with an Image
```bash
python test_system.py /path/to/image.jpg
```

### Test with curl
```bash
curl -X POST -F "image=@test.jpg" http://localhost:5000/esp32
```

---

## 📊 Viewing Results

### Web Interface
- **Dashboard**: http://localhost:5000
- Upload test images
- View real-time detections
- See processing results

### CSV Log
Open `detections.csv` in Excel or any spreadsheet software:
- Timestamp
- Person name
- Confidence score
- Image paths

### Processed Images
Check `images/processed/` folder for images with bounding boxes and labels

---

## ⚙️ Configuration

### Adjust Detection Sensitivity
Edit `app.py` line 109:
```python
if confidence > 0.5:  # Change threshold (0.0 - 1.0)
```

### Change Image Quality (ESP32)
Edit `esp32_example.ino`:
```cpp
config.frame_size = FRAMESIZE_VGA;  // QVGA, VGA, SVGA, XGA, HD, FHD
config.jpeg_quality = 12;            // 10-63 (lower = better quality)
```

### Change Capture Interval (ESP32)
```cpp
const unsigned long captureInterval = 5000; // milliseconds
```

---

## 🐛 Troubleshooting

| Problem | Solution |
|---------|----------|
| Server won't start | Check if port 5000 is available: `lsof -i :5000` |
| No faces detected | Ensure good lighting, frontal faces, clear images |
| Low confidence | Retrain model with more images or adjust threshold |
| ESP32 won't connect | Verify WiFi credentials and server IP address |
| Upload timeout | Increase timeout in ESP32 code: `http.setTimeout(15000)` |
| Camera init failed | Check power supply (needs 5V 2A) and connections |

---

## 📝 API Reference

### POST /esp32
Upload image for processing

**Request:**
```
POST /esp32
Content-Type: multipart/form-data

image: <file>
```

**Response:**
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
  "original_image": "images/received/...",
  "processed_image": "images/processed/..."
}
```

### GET /api/detections
Get recent detection logs

**Response:**
```json
[
  {
    "timestamp": "2025-10-17 14:30:45",
    "person_name": "John Doe",
    "confidence": "0.875",
    "image_path": "...",
    "processed_image_path": "..."
  }
]
```

---

## 🎓 Training Your Model

### Option 1: Teachable Machine (Easiest)
1. Go to https://teachablemachine.withgoogle.com/train/image
2. Create classes for each person
3. Upload 20-50 photos per person
4. Train the model
5. Export as "TensorFlow"
6. Download and extract to `my_model/`

### Option 2: Custom TensorFlow Model
Your model should:
- Accept input: `(224, 224, 3)` RGB images
- Output: Class probabilities
- Include `metadata.json` with labels

---

## 📁 File Structure

```
infineon-flask/
├── app.py                      # Main Flask application
├── requirements.txt            # Python dependencies
├── setup.sh                    # Setup script
├── run.sh                      # Run script
├── test_system.py             # Test script
├── esp32_example.ino          # ESP32 Arduino code
├── README.md                  # Full documentation
├── QUICKSTART.md              # This file
├── detections.csv             # Detection logs (auto-created)
├── .gitignore                 # Git ignore rules
├── my_model/                  # TensorFlow model
│   ├── model.json
│   ├── metadata.json
│   └── weights.bin
├── images/
│   ├── received/              # Original images
│   └── processed/             # Annotated images
└── templates/
    └── index.html             # Web interface
```

---

## 🔗 Useful Links

- [Teachable Machine](https://teachablemachine.withgoogle.com/)
- [ESP32-CAM Guide](https://randomnerdtutorials.com/esp32-cam-video-streaming-face-recognition-arduino-ide/)
- [OpenCV Documentation](https://docs.opencv.org/)
- [Flask Documentation](https://flask.palletsprojects.com/)
- [TensorFlow.js](https://www.tensorflow.org/js)

---

## 💡 Tips

1. **Better Recognition**: Use 30+ clear photos per person, various angles
2. **Faster Processing**: Lower ESP32 image resolution to QVGA
3. **Production Use**: Replace Haar Cascade with DNN-based face detector
4. **Security**: Add authentication to endpoints in production
5. **Scalability**: Use a database instead of CSV for large deployments

---

## 🆘 Need Help?

Check the full documentation in `README.md` for detailed information.

