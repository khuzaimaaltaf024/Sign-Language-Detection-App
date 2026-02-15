# Sign Language Recognition API

A production-ready backend API for **real-time camera-based** sign language to text translation, optimized for live recognition with threading, buffering, and hand detection.

## 🚀 Features

### 🎥 Real-Time Camera Recognition (NEW!)
- **Threading**: Background API calls for smooth performance
- **Frame Buffering**: Collects 2-3 seconds of video for better context
- **Hand Detection**: MediaPipe integration to detect when hands are present
- **Smart Throttling**: Limits API calls to 0.5-1 second intervals
- **Frame Preprocessing**: Automatic cropping and contrast enhancement
- **Native Video Processing**: Uses Gemini's video API for complete sentences

### 🤖 AI-Powered Recognition
- **Gemini AI**: Powered by Google's Gemini 2.0 Flash model
- **High Accuracy**: Optimized prompts for sign language detection
- **Context Awareness**: Processes video clips for better sentence understanding

### 📚 Additional Features
- **Smart Phrase Library**: Context-aware phrase suggestions and storage
- **WebSocket Support**: Real-time streaming recognition
- **Batch Processing**: Handle multiple files simultaneously
- **RESTful API**: Clean, documented endpoints for mobile integration
- **Production Ready**: Comprehensive error handling, logging, and monitoring

## 📋 System Requirements

- Python 3.8+
- OpenCV
- MediaPipe (for hand detection)
- FastAPI
- Uvicorn
- Valid Gemini API key

## 🛠️ Installation

1. **Clone and navigate to the backend directory**:
   ```bash
   cd /path/to/sign_gemini/backend
   ```

2. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

3. **Set up environment variables**:
   ```bash
   cp .env.example .env
   # Edit .env with your API keys and configuration
   ```

4. **Run the Streamlit app (Real-Time Camera)**:
   ```bash
   streamlit run app.py
   ```
   
   Or run the FastAPI server:
   ```bash
   python main.py
   # or
   uvicorn main:app --host 0.0.0.0 --port 8000 --reload
   ```

## 🎥 Quick Start: Real-Time Camera Recognition

```python
from recognizer import SignLanguageRecognizer
from realtime_recognizer import RealtimeRecognizer
import cv2

# Initialize
recognizer = SignLanguageRecognizer(api_key="your_gemini_key", model_type="gemini")
realtime = RealtimeRecognizer(
    recognizer=recognizer,
    buffer_duration=2.5,
    api_interval=0.75,
    enable_hand_detection=True,
    callback=lambda result: print(f"Translation: {result.get('text')}")
)

# Start processing
realtime.start()

# Open camera
cap = cv2.VideoCapture(0)

while True:
    ret, frame = cap.read()
    if not ret:
        break
    
    # Add frame for processing
    realtime.add_frame(frame)
    
    # Display
    cv2.imshow('Camera', frame)
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

# Cleanup
realtime.stop()
cap.release()
cv2.destroyAllWindows()
```

**For detailed guide, see [REALTIME_GUIDE.md](REALTIME_GUIDE.md)**

## 🔧 Configuration

### Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `API_KEY` | Gemini API key | Required |
| `MODEL_TYPE` | AI model type (always `gemini`) | `gemini` |
| `HOST` | Server host | `0.0.0.0` |
| `PORT` | Server port | `8000` |
| `DEBUG` | Debug mode | `false` |
| `LOG_LEVEL` | Logging level | `INFO` |
| `MAX_FILE_SIZE` | Maximum file size in bytes | `50000000` |
| `CONFIDENCE_THRESHOLD` | Minimum confidence for results | `70` |

## 📚 API Documentation

### Base URL
```
http://localhost:8000
```

### Authentication
Currently uses API key authentication. Set your API key in the environment variables.

### Endpoints

#### Health Check
```http
GET /health
```
Returns server health status.

#### Image Recognition
```http
POST /recognize/image
Content-Type: multipart/form-data

Parameters:
- file: Image file (JPEG, PNG)
```

**Response:**
```json
{
  "success": true,
  "text": "hello",
  "confidence": 85.5,
  "timestamp": "2024-01-01T12:00:00Z",
  "processing_time": 1.23,
  "metadata": {}
}
```

#### Video Recognition
```http
POST /recognize/video
Content-Type: multipart/form-data

Parameters:
- file: Video file (MP4, AVI, MOV)
- method: Processing method ("native" or "frames")
```

#### Batch Recognition
```http
POST /recognize/batch
Content-Type: multipart/form-data

Parameters:
- files: Multiple image/video files (max 10)
```

#### WebSocket Real-time Recognition
```
WS /ws/recognize
```
Send image frames as binary data, receive JSON responses with recognition results.

#### Phrase Library
```http
GET /phrases                    # Get stored phrases
POST /phrases                   # Add new phrase
GET /phrases/suggestions        # Get contextual suggestions
```

#### Configuration
```http
GET /config                     # Get current configuration
POST /config/model             # Update AI model
```

## 🔄 Integration with Mobile App

### Basic Usage Example (JavaScript/React Native)

```javascript
// Image recognition
const recognizeImage = async (imageUri) => {
  const formData = new FormData();
  formData.append('file', {
    uri: imageUri,
    type: 'image/jpeg',
    name: 'image.jpg'
  });

  const response = await fetch('http://your-server:8000/recognize/image', {
    method: 'POST',
    body: formData,
    headers: {
      'Content-Type': 'multipart/form-data',
    },
  });

  return await response.json();
};

// Real-time WebSocket
const ws = new WebSocket('ws://your-server:8000/ws/recognize');

ws.onmessage = (event) => {
  const result = JSON.parse(event.data);
  console.log('Recognition result:', result);
};

// Send frame data
ws.send(frameData);
```

### Swift/iOS Example

```swift
// Image recognition
func recognizeImage(image: UIImage) {
    guard let imageData = image.jpegData(compressionQuality: 0.8) else { return }
    
    var request = URLRequest(url: URL(string: "http://your-server:8000/recognize/image")!)
    request.httpMethod = "POST"
    
    let boundary = UUID().uuidString
    request.setValue("multipart/form-data; boundary=\(boundary)", forHTTPHeaderField: "Content-Type")
    
    var body = Data()
    body.append("--\(boundary)\r\n".data(using: .utf8)!)
    body.append("Content-Disposition: form-data; name=\"file\"; filename=\"image.jpg\"\r\n".data(using: .utf8)!)
    body.append("Content-Type: image/jpeg\r\n\r\n".data(using: .utf8)!)
    body.append(imageData)
    body.append("\r\n--\(boundary)--\r\n".data(using: .utf8)!)
    
    request.httpBody = body
    
    URLSession.shared.dataTask(with: request) { data, response, error in
        // Handle response
    }.resume()
}
```

## 🏗️ Architecture

```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   Mobile App    │───▶│   FastAPI       │───▶│   AI Models     │
│                 │    │   Backend       │    │   (Gemini AI)   │
└─────────────────┘    └─────────────────┘    └─────────────────┘
                              │
                              ▼
                       ┌─────────────────┐
                       │ Phrase Library  │
                       │ (Smart Storage) │
                       └─────────────────┘
```

### Components

1. **FastAPI Server** (`main.py`): Core API server with endpoints
2. **Recognition Engine** (`recognizer.py`): AI model integration
3. **Phrase Library** (`phrase_library.py`): Smart phrase storage and suggestions
4. **Configuration** (`config.py`): Environment and settings management
5. **Models** (`models.py`): Pydantic data models
6. **Utils** (`utils.py`): Helper functions and processors

## 🔍 Monitoring and Logging

The API includes comprehensive logging:

- Request/response logging
- Error tracking
- Performance metrics
- Health monitoring

Logs are written to both console and `sign_language_api.log` file.

## 🚀 Deployment

### Docker Deployment

```dockerfile
FROM python:3.9-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .
EXPOSE 8000

CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
```

### Production Considerations

1. **Security**: 
   - Use HTTPS in production
   - Implement proper authentication
   - Validate and sanitize all inputs

2. **Scalability**:
   - Use load balancers for multiple instances
   - Implement caching with Redis
   - Consider async processing for heavy workloads

3. **Monitoring**:
   - Set up health checks
   - Monitor API response times
   - Track error rates and model performance

## 🧪 Testing

Run the test suite:

```bash
pytest tests/
```

## 📈 Future Enhancements

- [ ] Text-to-Sign animation generation
- [ ] Real-time video call overlay
- [ ] Advanced phrase recommendation algorithms
- [ ] Multi-language support
- [ ] User authentication and profiles
- [ ] Analytics and usage tracking

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests
5. Submit a pull request

## 📄 License

This project is licensed under the MIT License.

## 🆘 Support

For issues and questions:
1. Check the API documentation at `/docs`
2. Review the logs for error details
3. Ensure your API keys are properly configured
4. Verify file formats and sizes are within limits

## 📞 API Reference

Complete API documentation is available at:
- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`
