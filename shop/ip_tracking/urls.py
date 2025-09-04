from django.urls import path
from . import views

urlpatterns = [
    path("login/anon/", views.login_anonymous, name="login_anonymous"),
    path("login/auth/", views.login_authenticated, name="login_authenticated"),
]
