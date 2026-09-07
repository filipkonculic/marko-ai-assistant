from django.urls import path

from accounts import views


app_name = "accounts"
urlpatterns = [
    path("csrf/", views.csrf_token, name="csrf"),
    path("login/", views.login_view, name="login"),
    path("me/", views.current_user, name="me"),
    path("logout/", views.logout_view, name="logout"),
]
