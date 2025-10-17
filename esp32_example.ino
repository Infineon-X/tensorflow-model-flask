/*
 * ESP32-CAM Face Recognition Upload Example
 * 
 * This sketch captures images from ESP32-CAM and sends them to 
 * the Flask server for face detection and recognition.
 * 
 * Hardware: ESP32-CAM (AI-Thinker)
 * Board: ESP32 Wrover Module
 */

#include <WiFi.h>
#include <HTTPClient.h>
#include "esp_camera.h"

// ============= CONFIGURATION =============
const char* ssid = "YOUR_WIFI_SSID";           // Replace with your WiFi SSID
const char* password = "YOUR_WIFI_PASSWORD";   // Replace with your WiFi password
const char* serverUrl = "http://192.168.1.100:5000/esp32"; // Replace with your server IP

// Capture interval in milliseconds
const unsigned long captureInterval = 5000; // 5 seconds

// ============= PIN DEFINITIONS FOR AI-THINKER ESP32-CAM =============
#define PWDN_GPIO_NUM     32
#define RESET_GPIO_NUM    -1
#define XCLK_GPIO_NUM      0
#define SIOD_GPIO_NUM     26
#define SIOC_GPIO_NUM     27

#define Y9_GPIO_NUM       35
#define Y8_GPIO_NUM       34
#define Y7_GPIO_NUM       39
#define Y6_GPIO_NUM       36
#define Y5_GPIO_NUM       21
#define Y4_GPIO_NUM       19
#define Y3_GPIO_NUM       18
#define Y2_GPIO_NUM        5
#define VSYNC_GPIO_NUM    25
#define HREF_GPIO_NUM     23
#define PCLK_GPIO_NUM     22

// ============= SETUP =============
void setup() {
  Serial.begin(115200);
  Serial.println("\n\nESP32-CAM Face Recognition Client");
  
  // Connect to WiFi
  Serial.printf("Connecting to %s", ssid);
  WiFi.begin(ssid, password);
  
  while (WiFi.status() != WL_CONNECTED) {
    delay(500);
    Serial.print(".");
  }
  
  Serial.println("\nWiFi Connected!");
  Serial.print("IP Address: ");
  Serial.println(WiFi.localIP());
  
  // Initialize camera
  if (initCamera()) {
    Serial.println("Camera initialized successfully");
  } else {
    Serial.println("Camera initialization failed!");
    ESP.restart();
  }
  
  Serial.println("\nSystem ready. Starting image capture...\n");
}

// ============= MAIN LOOP =============
void loop() {
  static unsigned long lastCapture = 0;
  
  if (millis() - lastCapture >= captureInterval) {
    lastCapture = millis();
    
    // Capture and send image
    captureAndSendImage();
  }
  
  delay(100);
}

// ============= CAMERA INITIALIZATION =============
bool initCamera() {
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
  
  // Image quality settings
  config.frame_size = FRAMESIZE_VGA;  // 640x480
  config.jpeg_quality = 12;           // 10-63, lower = better quality
  config.fb_count = 1;
  
  // Initialize camera
  esp_err_t err = esp_camera_init(&config);
  if (err != ESP_OK) {
    Serial.printf("Camera init failed with error 0x%x\n", err);
    return false;
  }
  
  // Adjust camera settings
  sensor_t * s = esp_camera_sensor_get();
  s->set_brightness(s, 0);     // -2 to 2
  s->set_contrast(s, 0);       // -2 to 2
  s->set_saturation(s, 0);     // -2 to 2
  s->set_special_effect(s, 0); // 0 = No Effect
  s->set_whitebal(s, 1);       // 0 = disable, 1 = enable
  s->set_awb_gain(s, 1);       // 0 = disable, 1 = enable
  s->set_wb_mode(s, 0);        // 0 to 4 - if awb_gain enabled
  s->set_exposure_ctrl(s, 1);  // 0 = disable, 1 = enable
  s->set_aec2(s, 0);           // 0 = disable, 1 = enable
  s->set_gain_ctrl(s, 1);      // 0 = disable, 1 = enable
  s->set_agc_gain(s, 0);       // 0 to 30
  s->set_gainceiling(s, (gainceiling_t)0);  // 0 to 6
  s->set_bpc(s, 0);            // 0 = disable, 1 = enable
  s->set_wpc(s, 1);            // 0 = disable, 1 = enable
  s->set_raw_gma(s, 1);        // 0 = disable, 1 = enable
  s->set_lenc(s, 1);           // 0 = disable, 1 = enable
  s->set_hmirror(s, 0);        // 0 = disable, 1 = enable
  s->set_vflip(s, 0);          // 0 = disable, 1 = enable
  s->set_dcw(s, 1);            // 0 = disable, 1 = enable
  s->set_colorbar(s, 0);       // 0 = disable, 1 = enable
  
  return true;
}

// ============= CAPTURE AND SEND IMAGE =============
void captureAndSendImage() {
  Serial.println("Capturing image...");
  
  // Capture photo
  camera_fb_t * fb = esp_camera_fb_get();
  if (!fb) {
    Serial.println("❌ Camera capture failed");
    return;
  }
  
  Serial.printf("Image captured: %d bytes\n", fb->len);
  
  // Send to server
  bool success = sendImageToServer(fb);
  
  // Release frame buffer
  esp_camera_fb_return(fb);
  
  if (success) {
    Serial.println("✓ Image sent successfully\n");
  } else {
    Serial.println("❌ Failed to send image\n");
  }
}

// ============= SEND IMAGE TO SERVER =============
bool sendImageToServer(camera_fb_t * fb) {
  if (WiFi.status() != WL_CONNECTED) {
    Serial.println("WiFi not connected");
    return false;
  }
  
  HTTPClient http;
  http.begin(serverUrl);
  http.setTimeout(10000); // 10 second timeout
  
  // Create multipart form data
  String boundary = "----WebKitFormBoundary7MA4YWxkTrZu0gW";
  http.addHeader("Content-Type", "multipart/form-data; boundary=" + boundary);
  
  String head = "--" + boundary + "\r\n";
  head += "Content-Disposition: form-data; name=\"image\"; filename=\"esp32.jpg\"\r\n";
  head += "Content-Type: image/jpeg\r\n\r\n";
  
  String tail = "\r\n--" + boundary + "--\r\n";
  
  // Calculate total payload size
  uint32_t totalLen = head.length() + fb->len + tail.length();
  
  // Allocate buffer for complete payload
  uint8_t *payload = (uint8_t*)malloc(totalLen);
  if (!payload) {
    Serial.println("Failed to allocate memory");
    http.end();
    return false;
  }
  
  // Build payload
  memcpy(payload, head.c_str(), head.length());
  memcpy(payload + head.length(), fb->buf, fb->len);
  memcpy(payload + head.length() + fb->len, tail.c_str(), tail.length());
  
  // Send POST request
  Serial.println("Sending to server...");
  int httpResponseCode = http.POST(payload, totalLen);
  
  // Handle response
  bool success = false;
  if (httpResponseCode > 0) {
    Serial.printf("Server response code: %d\n", httpResponseCode);
    
    String response = http.getString();
    Serial.println("Response: " + response);
    
    // Parse JSON response (basic check)
    if (response.indexOf("\"success\":true") > 0) {
      int detections = 0;
      int detectIdx = response.indexOf("\"num_detections\":");
      if (detectIdx > 0) {
        detections = response.substring(detectIdx + 17, detectIdx + 18).toInt();
        Serial.printf("✓ Detected %d face(s)\n", detections);
      }
      success = true;
    } else {
      Serial.println("No faces detected or error in processing");
    }
  } else {
    Serial.printf("HTTP Error: %d\n", httpResponseCode);
    Serial.println(http.errorToString(httpResponseCode));
  }
  
  // Cleanup
  free(payload);
  http.end();
  
  return success;
}

/*
 * USAGE INSTRUCTIONS:
 * 
 * 1. Install required libraries:
 *    - ESP32 board support in Arduino IDE
 *    - No additional libraries needed (using built-in WiFi and HTTPClient)
 * 
 * 2. Configure WiFi and server settings at the top of this file
 * 
 * 3. Select board: Tools > Board > ESP32 Arduino > AI Thinker ESP32-CAM
 * 
 * 4. Upload the sketch:
 *    - Connect ESP32-CAM to FTDI programmer
 *    - Connect GPIO 0 to GND for programming mode
 *    - Upload sketch
 *    - Disconnect GPIO 0 from GND
 *    - Press reset button
 * 
 * 5. Open Serial Monitor (115200 baud) to see status messages
 * 
 * TROUBLESHOOTING:
 * - If WiFi won't connect: Check SSID and password
 * - If camera init fails: Check connections and power supply (5V 2A recommended)
 * - If upload fails: Verify server URL and ensure Flask server is running
 * - If image quality is poor: Adjust jpeg_quality (lower = better, 10-12 recommended)
 */

