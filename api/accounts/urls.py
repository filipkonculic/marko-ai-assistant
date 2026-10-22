from django.urls import path

from accounts import views

app_name = "accounts"
urlpatterns = [
    path("csrf/", views.csrf_token, name="csrf"),
    path("login/", views.login_view, name="login"),
    path("password-reset/", views.reset_request, name="password-reset-request"),
    path("password-reset/confirm/", views.reset_confirm, name="password-reset-confirm"),
    path("me/", views.current_user, name="me"),
    path("logout/", views.logout_view, name="logout"),
    path("admin/users/", views.admin_user_list, name="admin-user-list"),
    path(
        "admin/users/<int:user_id>/",
        views.admin_user_detail,
        name="admin-user-detail",
    ),
    path(
        "admin/users/<int:user_id>/password/",
        views.admin_user_password,
        name="admin-user-password",
    ),
    path("admin/groups/", views.admin_group_list, name="admin-group-list"),
    path(
        "admin/groups/<int:group_id>/",
        views.admin_group_detail,
        name="admin-group-detail",
    ),
]
