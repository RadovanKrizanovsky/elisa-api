import json
import logging
import re
from django.utils.deprecation import MiddlewareMixin

logger = logging.getLogger('request_logger')

class RequestResponseLoggingMiddleware(MiddlewareMixin):
    """Middleware to log all requests and responses"""

    IGNORED_PATHS = [
        r'^/public/spec',  # Ignore OpenAPI spec paths
        r'^/static/',      # Optional: ignore static files
        r'^/api/v1/auth/', # Ignore auth paths
    ]

    def should_log(self, path):
        """Check if the path should be logged"""
        return not any(re.match(pattern, path) for pattern in self.IGNORED_PATHS)

    def process_request(self, request):
        """Log request details"""
        if not self.should_log(request.path):
            return

        request_data = {
            'method': request.method,
            'path': request.path,
            'query_params': dict(request.GET),
            #'headers': dict(request.headers),
        }

        # Try to get body data if it exists
        try:
            body = request.body.decode('utf-8')
            if body:
                request_data['body'] = json.loads(body)
        except (json.JSONDecodeError, UnicodeDecodeError):
            request_data['body'] = 'Unable to decode body'
        logger.info(f"\n=======  REQUEST INCOMING  ==================")
        logger.info(f"REQUEST: {json.dumps(request_data, indent=2)}")

    def process_response(self, request, response):
        """Log response details"""
        if not self.should_log(request.path):
            return response

        response_data = {
            'status_code': response.status_code,
            # 'headers': dict(response.headers),
        }

        # Try to get response content if it exists
        try:
            if hasattr(response, 'content'):
                content = response.content.decode('utf-8')
                if content:
                    response_data['content'] = json.loads(content)
        except (json.JSONDecodeError, UnicodeDecodeError):
            response_data['content'] = 'Unable to decode content'

        logger.info(f"RESPONSE: {json.dumps(response_data, indent=2)}")
        return response 