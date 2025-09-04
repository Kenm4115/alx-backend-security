# IP Tracking & Security Middleware

This project extends a Django application with **security and monitoring features** such as request logging, IP blocking, geolocation tracking, rate limiting, and anomaly detection.

---

## 📌 Features Implemented

### 1. Request Logging Middleware
- **Objective:** Log the IP address, timestamp, and path of every incoming request.
- **Implementation:**
  - `ip_tracking/middleware.py` → Custom middleware (`RequestLoggingMiddleware`).
  - `ip_tracking/models.py` → `RequestLog` model with fields:
    - `ip_address`
    - `timestamp`
    - `path`
- **Setup:**
  - Add middleware in `settings.py`:
    ```python
    MIDDLEWARE = [
        # ...
        "ip_tracking.middleware.RequestLoggingMiddleware",
    ]
    ```
  - Run migrations to create the database table.

---

### 2. IP Blocking
- **Objective:** Block requests from blacklisted IPs.
- **Implementation:**
  - `ip_tracking/models.py` → `BlockedIP` model.
  - Middleware updated to return **403 Forbidden** if request comes from a blocked IP.
  - Management command: `ip_tracking/management/commands/block_ip.py`
    - Usage:
      ```bash
      python manage.py block_ip 192.168.1.10
      ```

---

### 3. Geolocation Logging
- **Objective:** Enhance logging with geolocation data (country, city).
- **Implementation:**
  - Install:  
    ```bash
    pip install django-ipgeolocation
    ```
  - Extend `RequestLog` with `country` and `city` fields.
  - Middleware updated to fetch geolocation using `django-ipgeolocation`.
  - Results cached for **24 hours** to reduce API calls.

---

### 4. Rate Limiting
- **Objective:** Prevent abuse with request throttling.
- **Implementation:**
  - Install:  
    ```bash
    pip install django-ratelimit
    ```
  - Configured limits:
    - **Authenticated users:** 10 requests/minute
    - **Anonymous users:** 5 requests/minute
  - Example applied to login views in `ip_tracking/views.py` using `@ratelimit`.

---

### 5. Anomaly Detection
- **Objective:** Detect suspicious IP activity.
- **Implementation:**
  - `ip_tracking/models.py` → `SuspiciousIP` model.
  - `ip_tracking/tasks.py` → Celery task runs **hourly**:
    - Flags IPs with **>100 requests/hour**
    - Flags IPs accessing **sensitive paths** (`/admin`, `/login`)
  - Scheduled via Celery Beat:
    ```python
    app.conf.beat_schedule = {
        "detect-suspicious-ips-hourly": {
            "task": "ip_tracking.tasks.detect_suspicious_ips",
            "schedule": crontab(minute=0, hour="*"),
        },
    }
    ```

---

## 🚀 Running the Project

1. **Apply migrations:**
   ```bash
   python manage.py makemigrations ip_tracking
   python manage.py migrate
