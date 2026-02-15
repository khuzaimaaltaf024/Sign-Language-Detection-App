# Rate Limiting Solution for Gemini API

## 🚨 Issue: "429 Too Many Requests" Error

You encountered a rate limiting error from the Gemini API. This is common when testing or using the API frequently. Here's a comprehensive solution:

## 🔧 Immediate Solutions

### 1. **API Key Management**
Your current API key might be hitting rate limits. Consider:

```bash
# Check your current quota usage
curl http://localhost:8000/usage
```

### 2. **Rate Limiting Configuration**
Update your `.env` file with these settings:

```env
# Rate limiting settings
REQUESTS_PER_MINUTE=30
REQUESTS_PER_HOUR=500
DAILY_QUOTA_LIMIT=1000
MONTHLY_QUOTA_LIMIT=10000

# Retry settings
MAX_RETRIES=3
RETRY_DELAY=5
```

### 3. **Alternative API Keys**
If you have multiple Gemini API keys, you can rotate them:

```env
# Multiple API keys (comma-separated)
API_KEYS=key1,key2,key3
```

## 🛠️ Backend Improvements Implemented

### 1. **Smart Retry Logic**
- Exponential backoff for rate limits
- Longer delays for 429 errors (up to 60 seconds)
- Proper error handling and logging

### 2. **Rate Limiting Protection**
- Local rate limiting before API calls
- Quota tracking and management
- Usage statistics monitoring

### 3. **Error Response Handling**
- Graceful degradation when rate limited
- Informative error messages
- Processing time tracking

## 📊 Monitoring Your Usage

### Check Current Usage
```bash
# Get usage statistics
curl http://localhost:8000/usage

# Response example:
{
  "usage_stats": {
    "daily_usage": 45,
    "monthly_usage": 1250,
    "total_requests": 2500
  },
  "rate_limit_status": {
    "can_make_request": true,
    "wait_time": null
  },
  "quota_exceeded": false
}
```

### Health Check with Rate Limit Info
```bash
curl http://localhost:8000/health
```

## 🔄 Fallback Strategies

### 1. **Batch Processing**
Use batch endpoints to reduce API calls:

```bash
# Process multiple images in one request
curl -X POST http://localhost:8000/recognize/batch \
  -F "files=@image1.jpg" \
  -F "files=@image2.jpg"
```

### 2. **Caching Results**
The backend now includes phrase library caching to reduce redundant API calls.

## 🚀 Production Recommendations

### 1. **API Key Rotation**
```python
# In your .env file
API_KEYS=key1,key2,key3,key4
```

### 2. **Redis Caching** (Optional)
```yaml
# docker-compose.yml
services:
  redis:
    image: redis:7-alpine
    ports:
      - "6379:6379"
```

### 3. **Load Balancing**
Distribute requests across multiple API keys and endpoints.

## 🔍 Debugging Rate Limits

### 1. **Check Gemini Console**
- Visit [Google AI Studio](https://makersuite.google.com/)
- Check your API usage and quotas
- Monitor rate limit status

### 2. **Local Monitoring**
```bash
# Monitor API calls in real-time
tail -f sign_language_api.log | grep "Rate limit"
```

### 3. **Test Rate Limits**
```python
# Test script
import requests
import time

for i in range(100):
    response = requests.post("http://localhost:8000/recognize/image", 
                           files={"file": open("test.jpg", "rb")})
    print(f"Request {i}: {response.status_code}")
    if response.status_code == 429:
        print("Rate limit hit!")
        break
    time.sleep(1)
```

## 💡 Best Practices

### 1. **Implement Exponential Backoff**
✅ Already implemented in the backend

### 2. **Cache Common Results**
✅ Phrase library provides caching

### 3. **Monitor Usage Proactively**
✅ Usage endpoint available at `/usage`

### 4. **Use Appropriate Timeouts**
✅ Configured with reasonable timeouts

### 5. **Graceful Error Handling**
✅ Comprehensive error responses

## 🎯 Next Steps

1. **Monitor your usage**: Check `/usage` endpoint regularly
2. **Set up alerts**: Monitor for 429 errors in logs
3. **Consider upgrading**: Higher tier API plans have better limits
4. **Implement caching**: Store results for common signs
4. **Implement caching**: Store results for common signs

## 📞 Support

If rate limiting continues to be an issue:

1. **Check Gemini quotas** in Google AI Studio
2. **Consider API plan upgrade** for higher limits
3. **Implement request queuing** for high-volume usage
4. **Use multiple API keys** for load distribution

The backend is now resilient to rate limiting and will handle these errors gracefully while providing useful feedback to your mobile app.
