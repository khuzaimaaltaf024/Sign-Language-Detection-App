"""
Rate limiting and quota management for Sign Language Recognition API
"""

import time
import logging
from typing import Dict, Optional
from datetime import datetime, timedelta
import json
import os

class RateLimiter:
    """Simple rate limiter for API calls"""
    
    def __init__(self, requests_per_minute: int = 60, requests_per_hour: int = 1000):
        self.requests_per_minute = requests_per_minute
        self.requests_per_hour = requests_per_hour
        self.minute_requests = []
        self.hour_requests = []
        self.logger = logging.getLogger(__name__)
        
    def can_make_request(self) -> bool:
        """Check if we can make a request without hitting rate limits"""
        now = datetime.now()
        
        # Clean old requests
        self._clean_old_requests(now)
        
        # Check minute limit
        if len(self.minute_requests) >= self.requests_per_minute:
            return False
            
        # Check hour limit
        if len(self.hour_requests) >= self.requests_per_hour:
            return False
            
        return True
    
    def record_request(self):
        """Record a new request"""
        now = datetime.now()
        self.minute_requests.append(now)
        self.hour_requests.append(now)
        
    def _clean_old_requests(self, now: datetime):
        """Remove old requests from tracking"""
        minute_ago = now - timedelta(minutes=1)
        hour_ago = now - timedelta(hours=1)
        
        self.minute_requests = [req for req in self.minute_requests if req > minute_ago]
        self.hour_requests = [req for req in self.hour_requests if req > hour_ago]
    
    def get_wait_time(self) -> Optional[float]:
        """Get how long to wait before next request"""
        if self.can_make_request():
            return None
            
        now = datetime.now()
        
        # Check minute limit
        if len(self.minute_requests) >= self.requests_per_minute:
            oldest_minute_request = min(self.minute_requests)
            wait_until = oldest_minute_request + timedelta(minutes=1)
            return (wait_until - now).total_seconds()
        
        # Check hour limit
        if len(self.hour_requests) >= self.requests_per_hour:
            oldest_hour_request = min(self.hour_requests)
            wait_until = oldest_hour_request + timedelta(hours=1)
            return (wait_until - now).total_seconds()
        
        return None

class APIQuotaManager:
    """Manage API quotas and usage tracking"""
    
    def __init__(self, quota_file: str = "api_quota.json"):
        self.quota_file = quota_file
        self.usage_data = self._load_usage_data()
        self.logger = logging.getLogger(__name__)
        
    def _load_usage_data(self) -> Dict:
        """Load usage data from file"""
        if os.path.exists(self.quota_file):
            try:
                with open(self.quota_file, 'r') as f:
                    return json.load(f)
            except Exception as e:
                self.logger.error(f"Error loading quota data: {e}")
        
        return {
            "daily_usage": {},
            "monthly_usage": {},
            "total_requests": 0,
            "last_reset": datetime.now().isoformat()
        }
    
    def _save_usage_data(self):
        """Save usage data to file"""
        try:
            with open(self.quota_file, 'w') as f:
                json.dump(self.usage_data, f, indent=2)
        except Exception as e:
            self.logger.error(f"Error saving quota data: {e}")
    
    def record_api_call(self, model_type: str = "gemini"):
        """Record an API call"""
        today = datetime.now().strftime("%Y-%m-%d")
        month = datetime.now().strftime("%Y-%m")
        
        # Initialize if needed
        if today not in self.usage_data["daily_usage"]:
            self.usage_data["daily_usage"][today] = {}
        if model_type not in self.usage_data["daily_usage"][today]:
            self.usage_data["daily_usage"][today][model_type] = 0
            
        if month not in self.usage_data["monthly_usage"]:
            self.usage_data["monthly_usage"][month] = {}
        if model_type not in self.usage_data["monthly_usage"][month]:
            self.usage_data["monthly_usage"][month][model_type] = 0
        
        # Increment counters
        self.usage_data["daily_usage"][today][model_type] += 1
        self.usage_data["monthly_usage"][month][model_type] += 1
        self.usage_data["total_requests"] += 1
        
        # Save data
        self._save_usage_data()
        
        self.logger.info(f"API call recorded: {model_type} (Daily: {self.usage_data['daily_usage'][today][model_type]})")
    
    def get_usage_stats(self) -> Dict:
        """Get current usage statistics"""
        today = datetime.now().strftime("%Y-%m-%d")
        month = datetime.now().strftime("%Y-%m")
        
        daily_total = sum(self.usage_data["daily_usage"].get(today, {}).values())
        monthly_total = sum(self.usage_data["monthly_usage"].get(month, {}).values())
        
        return {
            "daily_usage": daily_total,
            "monthly_usage": monthly_total,
            "total_requests": self.usage_data["total_requests"],
            "daily_by_model": self.usage_data["daily_usage"].get(today, {}),
            "monthly_by_model": self.usage_data["monthly_usage"].get(month, {})
        }
    
    def is_quota_exceeded(self, daily_limit: int = 1000, monthly_limit: int = 10000) -> bool:
        """Check if quota limits are exceeded"""
        stats = self.get_usage_stats()
        
        if stats["daily_usage"] >= daily_limit:
            self.logger.warning(f"Daily quota exceeded: {stats['daily_usage']}/{daily_limit}")
            return True
            
        if stats["monthly_usage"] >= monthly_limit:
            self.logger.warning(f"Monthly quota exceeded: {stats['monthly_usage']}/{monthly_limit}")
            return True
            
        return False

# Global instances
rate_limiter = RateLimiter()
quota_manager = APIQuotaManager()
