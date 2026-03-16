from django.http import JsonResponse
from django.utils.deprecation import MiddlewareMixin
from rest_framework import status
from elisa.utils.serializers import err_response

class ErrorHandlerMiddleware(MiddlewareMixin):
    """Middleware to normalize error responses"""

    def process_response(self, request, response):
        if 200 <= response.status_code < 300:
            return response
        try:
            # Parse the original error content
            error_content = response.data if hasattr(response, 'data') else response.content
            return err_response(str(error_content),response.status_code)

        except Exception as e:
            # Fallback for any errors in error handling
            return err_response(f"Internal server error: {str(e)}",500)