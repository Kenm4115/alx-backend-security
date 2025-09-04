from celery import shared_task
from django.utils import timezone
from datetime import timedelta
from ip_tracking.models import RequestLog, SuspiciousIP

SENSITIVE_PATHS = ["/admin", "/login"]


@shared_task
def detect_suspicious_ips():
    """
    Detect IPs making >100 requests/hour or accessing sensitive paths.
    """
    one_hour_ago = timezone.now() - timedelta(hours=1)

    # --- Check for rate anomalies (>100 req/hour) ---
    logs = (
        RequestLog.objects.filter(timestamp__gte=one_hour_ago)
        .values("ip_address")
        .annotate(count=models.Count("id"))
    )

    for entry in logs:
        if entry["count"] > 100:
            SuspiciousIP.objects.get_or_create(
                ip_address=entry["ip_address"],
                reason=f"Excessive requests ({entry['count']} in last hour).",
            )

    # --- Check for sensitive path access ---
    sensitive_logs = RequestLog.objects.filter(
        timestamp__gte=one_hour_ago, path__in=SENSITIVE_PATHS
    ).values_list("ip_address", "path")

    for ip, path in sensitive_logs:
        SuspiciousIP.objects.get_or_create(
            ip_address=ip,
            reason=f"Accessed sensitive path: {path}",
        )
