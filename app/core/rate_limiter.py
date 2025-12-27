from functools import wraps
from time import time
from collections import defaultdict
from typing import Dict, Tuple
from fastapi import HTTPException, status
from app.core.config import settings
from app.core.logger import logger


class RateLimiter:
    def __init__(self):
        self.requests: Dict[str, list] = defaultdict(list)
        self.enabled = settings.RATE_LIMIT_ENABLED
        self.per_minute_limit = settings.RATE_LIMIT_PER_MINUTE
        self.per_hour_limit = settings.RATE_LIMIT_PER_HOUR

    def _clean_old_requests(self, key: str, window_seconds: int) -> None:
        """Remove requests older than the time window"""
        current_time = time()
        cutoff_time = current_time - window_seconds
        self.requests[key] = [
            req_time for req_time in self.requests[key]
            if req_time > cutoff_time
        ]

    def check_rate_limit(self, identifier: str) -> Tuple[bool, dict]:
        """
        Check if request is within rate limits
        Returns (is_allowed, info_dict)
        """
        if not self.enabled:
            return True, {"rate_limit_enabled": False}

        current_time = time()
        
        # Clean old requests
        self._clean_old_requests(identifier, 3600)  # 1 hour
        
        # Count requests in last minute
        minute_requests = len([
            t for t in self.requests[identifier]
            if t > current_time - 60
        ])
        
        # Count requests in last hour
        hour_requests = len(self.requests[identifier])
        
        # Check limits
        if minute_requests >= self.per_minute_limit:
            logger.warning(f"Rate limit exceeded (per minute) for {identifier}")
            return False, {
                "error": "rate_limit_exceeded",
                "limit": self.per_minute_limit,
                "window": "minute",
                "retry_after": 60
            }
        
        if hour_requests >= self.per_hour_limit:
            logger.warning(f"Rate limit exceeded (per hour) for {identifier}")
            return False, {
                "error": "rate_limit_exceeded",
                "limit": self.per_hour_limit,
                "window": "hour",
                "retry_after": 3600
            }
        
        # Add current request
        self.requests[identifier].append(current_time)
        
        return True, {
            "rate_limit_enabled": True,
            "requests_this_minute": minute_requests + 1,
            "requests_this_hour": hour_requests + 1,
            "minute_limit": self.per_minute_limit,
            "hour_limit": self.per_hour_limit
        }

    def clear_limits(self, identifier: str) -> None:
        """Clear rate limits for an identifier"""
        if identifier in self.requests:
            del self.requests[identifier]
            logger.info(f"Rate limits cleared for {identifier}")


# Global rate limiter instance
rate_limiter = RateLimiter()


def rate_limit(identifier_func=None):
    """
    Decorator for rate limiting endpoints
    identifier_func: function to extract identifier from request (defaults to IP)
    """
    def decorator(func):
        @wraps(func)
        async def wrapper(*args, **kwargs):
            # Extract identifier (default to 'global' for now)
            identifier = 'global'
            if identifier_func:
                try:
                    identifier = identifier_func(*args, **kwargs)
                except Exception as e:
                    logger.error(f"Error extracting identifier: {str(e)}")
            
            # Check rate limit
            allowed, info = rate_limiter.check_rate_limit(identifier)
            
            if not allowed:
                raise HTTPException(
                    status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                    detail={
                        "message": "Rate limit exceeded",
                        "retry_after": info.get("retry_after"),
                        "limit": info.get("limit"),
                        "window": info.get("window")
                    }
                )
            
            # Execute function
            return await func(*args, **kwargs)
        
        return wrapper
    return decorator

