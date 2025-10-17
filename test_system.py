#!/usr/bin/env python3
"""
Quick test script to verify the face recognition system
"""

import os
import requests
import sys
from pathlib import Path

SERVER_URL = "http://localhost:5000"

def test_server_connection():
    """Test if server is running"""
    print("🔍 Testing server connection...")
    try:
        response = requests.get(SERVER_URL, timeout=5)
        if response.status_code == 200:
            print("✓ Server is running!")
            return True
        else:
            print(f"❌ Server returned status code: {response.status_code}")
            return False
    except requests.exceptions.ConnectionError:
        print("❌ Cannot connect to server. Is it running?")
        print("   Run: python app.py")
        return False
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

def test_esp32_endpoint(image_path=None):
    """Test ESP32 endpoint with a sample image"""
    print("\n🖼️  Testing ESP32 endpoint...")
    
    # If no image provided, try to find a test image
    if not image_path:
        test_dirs = ['images/received', 'images/processed', '.']
        for test_dir in test_dirs:
            if os.path.exists(test_dir):
                for file in os.listdir(test_dir):
                    if file.lower().endswith(('.jpg', '.jpeg', '.png')):
                        image_path = os.path.join(test_dir, file)
                        break
            if image_path:
                break
    
    if not image_path or not os.path.exists(image_path):
        print("❌ No test image found.")
        print("   Please provide an image path as argument:")
        print("   python test_system.py /path/to/image.jpg")
        return False
    
    print(f"   Using test image: {image_path}")
    
    try:
        with open(image_path, 'rb') as f:
            files = {'image': ('test.jpg', f, 'image/jpeg')}
            response = requests.post(
                f"{SERVER_URL}/esp32",
                files=files,
                timeout=30
            )
        
        if response.status_code == 200:
            data = response.json()
            print("✓ ESP32 endpoint working!")
            print(f"   Detections: {data.get('num_detections', 0)}")
            
            if data.get('detections'):
                print("\n   Detected faces:")
                for det in data['detections']:
                    print(f"   - {det['name']}: {det['confidence']}")
            
            print(f"\n   Processed image saved to: {data.get('processed_image', 'N/A')}")
            return True
        else:
            print(f"❌ Request failed with status code: {response.status_code}")
            print(f"   Response: {response.text}")
            return False
            
    except Exception as e:
        print(f"❌ Error testing endpoint: {e}")
        return False

def test_detections_api():
    """Test detections API endpoint"""
    print("\n📊 Testing detections API...")
    try:
        response = requests.get(f"{SERVER_URL}/api/detections", timeout=5)
        if response.status_code == 200:
            data = response.json()
            print(f"✓ Detections API working!")
            print(f"   Total records: {len(data)}")
            if data:
                print(f"   Latest detection: {data[0].get('person_name', 'Unknown')}")
            return True
        else:
            print(f"❌ API returned status code: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

def check_model():
    """Check if model files exist"""
    print("\n🤖 Checking model files...")
    model_files = ['model.json', 'metadata.json', 'weights.bin']
    model_dir = 'my_model'
    
    all_exist = True
    for file in model_files:
        path = os.path.join(model_dir, file)
        if os.path.exists(path):
            print(f"✓ Found: {file}")
        else:
            print(f"❌ Missing: {file}")
            all_exist = False
    
    return all_exist

def check_directories():
    """Check if required directories exist"""
    print("\n📁 Checking directories...")
    required_dirs = ['images/received', 'images/processed', 'templates', 'my_model']
    
    all_exist = True
    for dir_path in required_dirs:
        if os.path.exists(dir_path):
            print(f"✓ {dir_path}")
        else:
            print(f"❌ Missing: {dir_path}")
            all_exist = False
    
    return all_exist

def main():
    print("=" * 60)
    print("ESP32 Face Recognition System - Test Script")
    print("=" * 60)
    
    # Check model files
    model_ok = check_model()
    
    # Check directories
    dirs_ok = check_directories()
    
    if not model_ok:
        print("\n⚠️  Warning: Model files missing. Please add your model to my_model/")
        print("   You can export a model from Teachable Machine:")
        print("   https://teachablemachine.withgoogle.com/")
    
    if not dirs_ok:
        print("\n⚠️  Warning: Some directories are missing.")
        print("   They will be created automatically when the server runs.")
    
    # Test server
    if not test_server_connection():
        print("\n❌ Cannot continue testing without server running.")
        print("\nTo start the server:")
        print("   python app.py")
        sys.exit(1)
    
    # Test API endpoints
    test_detections_api()
    
    # Test image upload
    image_path = sys.argv[1] if len(sys.argv) > 1 else None
    test_esp32_endpoint(image_path)
    
    print("\n" + "=" * 60)
    print("Testing complete!")
    print("=" * 60)
    print("\nNext steps:")
    print("1. Open http://localhost:5000 in your browser")
    print("2. Upload test images through the web interface")
    print("3. Configure your ESP32 with the provided example code")
    print("\n")

if __name__ == '__main__':
    main()

