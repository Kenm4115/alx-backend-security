from django.http import HttpResponseForbidden
from django.utils.timezone import now
from django.core.cache import cache
from ipgeolocation import IpGeoLocation
from .models import RequestLog, BlockedIP


class RequestLoggingMiddleware:
    """
    Middleware to log IP, timestamp, path, and geolocation
    (country, city). Blocks blacklisted IPs.
    """

    def __init__(self, get_response):
        self.get_response = get_response
        self.geo = IpGeoLocation()

    def __call__(self, request):
        ip = self.get_client_ip(request)

        # Block if IP is blacklisted
        if BlockedIP.objects.filter(ip_address=ip).exists():
            return HttpResponseForbidden("Your IP has been blocked.")

        # Try to get cached geolocation
        geo_data = cache.get(f"geo_{ip}")
        if not geo_data:
            try:
                geo_info = self.geo.lookup(ip)
                geo_data = {
                    "country": geo_info.get("country_name"),
                    "city": geo_info.get("city"),
                }
            except Exception:
                geo_data = {"country": None, "city": None}

            # Cache result for 24h
            cache.set(f"geo_{ip}", geo_data, timeout=60 * 60 * 24)

        # Log request
        RequestLog.objects.create(
            ip_address=ip,
            timestamp=now(),
            path=request.path,
            country=geo_data["country"],
            city=geo_data["city"],
        )

        response = self.get_response(request)
        return response

    def get_client_ip(self, request):
        """Extract client IP address"""
        x_forwarded_for = request.META.get("HTTP_X_FORWARDED_FOR")
        if x_forwarded_for:
            ip = x_forwarded_for.split(",")[0].strip()
        else:
            ip = request.META.get("REMOTE_ADDR")
        return ip
