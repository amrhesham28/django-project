from .models import VisitLog


class VisitLoggerMiddleware:
    """Custom middleware to log user visits."""

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        response = self.get_response(request)

        # Skip static/media files and admin
        if not request.path.startswith(('/static/', '/media/', '/admin/')):
            try:
                ip = self.get_client_ip(request)
                VisitLog.objects.create(
                    ip_address=ip,
                    path=request.path,
                    user_agent=request.META.get('HTTP_USER_AGENT', '')[:500],
                )
            except Exception:
                pass  # Don't break the site if logging fails

        return response

    @staticmethod
    def get_client_ip(request):
        x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
        if x_forwarded_for:
            return x_forwarded_for.split(',')[0].strip()
        return request.META.get('REMOTE_ADDR', '0.0.0.0')
