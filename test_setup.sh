#!/bin/bash

# Quick Test Script for Real-Time Sign Language Recognition
# This script tests the full backend connectivity

echo "======================================================"
echo "Testing Sign Language Recognition Backend"
echo "======================================================"
echo ""

# Colors
GREEN='\033[0;32m'
RED='\033[0;31m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Test 1: Local Backend
echo -e "${YELLOW}Test 1: Local Backend Health Check${NC}"
if curl -s http://localhost:8000/health > /dev/null; then
    echo -e "${GREEN}✓ Local backend is running${NC}"
else
    echo -e "${RED}✗ Local backend is not responding${NC}"
fi
echo ""

# Test 2: Ngrok Tunnel
echo -e "${YELLOW}Test 2: Ngrok Tunnel Health Check${NC}"
NGROK_URL=$(curl -s http://localhost:4040/api/tunnels | grep -o '"public_url":"[^"]*' | grep -o 'https://[^"]*' | head -1)
if [ -z "$NGROK_URL" ]; then
    echo -e "${RED}✗ Ngrok tunnel not found${NC}"
else
    echo -e "${GREEN}✓ Ngrok tunnel: $NGROK_URL${NC}"
    
    # Test ngrok endpoint
    if curl -s $NGROK_URL/health > /dev/null; then
        echo -e "${GREEN}✓ Ngrok endpoint is accessible${NC}"
    else
        echo -e "${RED}✗ Ngrok endpoint is not accessible${NC}"
    fi
fi
echo ""

# Test 3: Backend Configuration
echo -e "${YELLOW}Test 3: Backend Configuration${NC}"
CONFIG=$(curl -s http://localhost:8000/config)
if echo "$CONFIG" | grep -q "model_type"; then
    echo -e "${GREEN}✓ Backend configuration loaded${NC}"
    echo "Model Type: $(echo $CONFIG | grep -o '"model_type":"[^"]*' | cut  -d'"' -f4)"
else
    echo -e "${RED}✗ Configuration error${NC}"
fi
echo ""

# Test 4: Frontend .env
echo -e "${YELLOW}Test 4: Frontend Configuration${NC}"
if [ -f "/home/khuzaima/Downloads/sign_gemini/frontend/.env" ]; then
    echo -e "${GREEN}✓ Frontend .env file exists${NC}"
    if grep -q "EXPO_PUBLIC_API_URL" "/home/khuzaima/Downloads/sign_gemini/frontend/.env"; then
        API_URL=$(grep "EXPO_PUBLIC_API_URL" "/home/khuzaima/Downloads/sign_gemini/frontend/.env" | cut -d'=' -f2)
        echo -e "${GREEN}✓ API URL configured: $API_URL${NC}"
    else
        echo -e "${RED}✗ API URL not configured in .env${NC}"
    fi
else
    echo -e "${RED}✗ Frontend .env file not found${NC}"
fi
echo ""

# Summary
echo "======================================================"
echo -e "${GREEN}Setup Summary${NC}"
echo "======================================================"
echo ""
echo "Backend Server: http://0.0.0.0:8000"
echo "Ngrok URL: $NGROK_URL"
echo ""
echo "To start frontend:"
echo "  cd /home/khuzaima/Downloads/sign_gemini/frontend"
echo "  npm start"
echo ""
echo "Then open the app and go to the 'Video Call' tab!"
echo "======================================================"
