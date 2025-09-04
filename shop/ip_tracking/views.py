from django.http import JsonResponse
from ratelimit.decorators import ratelimit


# Anonymous users → 5 requests/minute
@ratelimit(key="ip", rate="5/m", block=True, method="POST")
def login_anonymous(request):
    return JsonResponse({"message": "Anonymous login attempt"})


# Authenticated users → 10 requests/minute
@ratelimit(key="user_or_ip", rate="10/m", block=True, method="POST")
def login_authenticated(request):
    return JsonResponse({"message": "Authenticated login attempt"})


def user_or_ip(request):
    """
    Helper function: use user ID if authenticated, else fallback to IP.
    """
    if request.user.is_authenticated:
        return str(request.user.pk)
    return request.META.get("REMOTE_ADDR")
