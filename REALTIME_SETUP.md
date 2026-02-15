# Real-Time Sign Language Recognition Setup

## 🎯 Overview
This guide will help you test the real-time sign language recognition feature using your frontend React Native app connected to the backend API.

## 📋 Architecture

```
Frontend (React Native/Expo)
    ↓
ngrok tunnel (https://invariably-torchy-mara.ngrok-free.dev)
    ↓
Backend FastAPI (localhost:8000)
    ↓
Gemini AI API
```

## ✅ Current Status

### Backend (Running ✓)
- **Server**: Running on `http://0.0.0.0:8000`
- **API Key**: Loaded from `.env` file
- **Ngrok URL**: `https://invariably-torchy-mara.ngrok-free.dev`

### Frontend (Ready to Start)
- **API URL**: Configured in `.env` → `EXPO_PUBLIC_API_URL`
- **Video Recording**: Enabled via `useVideoRecording` hook
- **Real-time Translation**: Ready on the Call screen

## 🚀 How to Test Real-Time Recognition

### Option 1: Using the React Native App (Recommended)

1. **Start the Frontend**
   ```bash
   cd /home/khuzaima/Downloads/sign_gemini/frontend
   npm start
   # or
   npx expo start
   ```

2. **Open the App**
   - Scan the QR code with Expo Go app on your phone
   - Or press `w` to open in web browser
   - Or press `a` for Android emulator

3. **Navigate to "Video Call" Tab**
   - Click "Start Call" button
   - Allow camera permissions
   - Click the **Play/Record button** (middle button in controls)
   - **Make sign language gestures**
   - Click the **Stop button** to process
   - See the translation appear in real-time!

### Option 2: Using Streamlit (Simple Web UI)

1. **Access Streamlit** (Already running)
   - **Note**: Streamlit doesn't support true real-time continuous recognition
   - It only captures snapshots
   - Not recommended for real-time testing

## 📱 Testing Real-Time Features

The frontend app has a **"Video Call"** screen that:

1. **Continuous Camera Stream**: Shows live camera feed
2. **Recording Button**: Press the Play/Record button to start
3. **Auto-Processing**: After 2-3 seconds, automatically sends to backend
4. **Live Translation**: Shows translation results instantly
5. **Confidence Score**: Displays AI confidence level

### What to Expect:

1. **Press Record** → Camera starts recording
2. **Make Sign Language Gestures** → System buffers 2-3 seconds
3. **Auto-Send to API** → Video sent to backend
4. **Translation Appears** → Results show in overlay
5. **Continuous Loop** → Repeat for more translations

## 🔧 Configuration Files

### Backend `.env`
```bash
/home/khuzaima/Downloads/sign_gemini/backend/.env
```
- Contains: `API_KEY=AIzaSyA_gNNAA_70kOgHw358fSmq9bMMly416yM`

### Frontend `.env`
```bash
/home/khuzaima/Downloads/sign_gemini/frontend/.env
```
- Contains: `EXPO_PUBLIC_API_URL=https://invariably-torchy-mara.ngrok-free.dev`

## 🎨 Frontend Features

The React Native app (`call.tsx`) includes:

- ✅ **Camera Integration**: Expo Camera with front/back flip
- ✅ **Video Recording**: Records sign language gestures
- ✅ **Backend Connection**: Connects to FastAPI backend
- ✅ **Real-time Translation**: Shows translation results
- ✅ **Confidence Display**: Shows AI confidence percentage
- ✅ **Error Handling**: Displays connection/processing errors
- ✅ **Beautiful UI**: Modern dark theme with gradients

## 🌐 API Endpoints

The frontend uses these backend endpoints:

- **GET** `/health` - Check backend status
- **GET** `/config` - Get configuration
- **POST** `/recognize/video` - Translate sign language video
- **POST** `/sign-to-speech/video` - Video to speech (with TTS)
- **POST** `/tts` - Text to speech only

## 🐛 Troubleshooting

### Backend Not Responding
```bash
# Check if backend is running
curl http://localhost:8000/health

# Restart backend
cd /home/khuzaima/Downloads/sign_gemini/backend
python3 main.py
```

### Ngrok Tunnel Expired
```bash
# Restart ngrok
pkill ngrok
ngrok http 8000

# Update frontend .env with new ngrok URL
```

### Frontend Can't Connect
```bash
# Test ngrok URL directly
curl https://invariably-torchy-mara.ngrok-free.dev/health

# Restart frontend
cd /home/khuzaima/Downloads/sign_gemini/frontend
npm start
```

### Camera Not Working
- Grant camera permissions in Expo Go app
- Try flipping camera (front/back)
- Check if camera is available on device

## 📊 Backend Performance

- **Buffer Duration**: 2.5 seconds of video
- **API Interval**: Calls every 1 second (minimum)
- **Hand Detection**: MediaPipe with 70% confidence
- **Frame Preprocessing**: CLAHE contrast enhancement
- **Model**: Gemini 1.5 Flash (fast & accurate)

## 🎯 Next Steps

1. **Start Frontend**: `cd frontend && npm start`
2. **Open App**: Scan QR code or use emulator
3. **Test Recording**: Navigate to "Video Call" tab
4. **Make Signs**: Record sign language gestures
5. **See Results**: Translation appears instantly!

## 🔑 Important Notes

- **Ngrok Free Tier**: URL changes when ngrok restarts
- **Update `.env`**: If ngrok URL changes, update `EXPO_PUBLIC_API_URL`
- **API Limits**: Gemini API has rate limits
- **Video Quality**: Better lighting = better recognition
- **Hand Visibility**: Keep hands clearly visible in frame

## 💡 Tips for Best Results

1. **Good Lighting**: Use bright, even lighting
2. **Clear Background**: Solid color backgrounds work best
3. **Full Hand Visibility**: Keep entire hand in frame
4. **Steady Movements**: Slow, deliberate signs
5. **Close to Camera**: Stay within 2-3 feet
6. **Test Common Signs**: Start with simple signs (hello, thank you, etc.)

---

**Ready to test!** Start the frontend app and navigate to the "Video Call" tab. 🚀
