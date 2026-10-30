from django.urls import path

from scheduling import views

urlpatterns = [
    path(
        "proposals/<int:proposal_id>/",
        views.calendar_proposal_detail,
        name="calendar-proposal-detail",
    ),
    path(
        "proposals/<int:proposal_id>/confirm/",
        views.calendar_proposal_confirm,
        name="calendar-proposal-confirm",
    ),
    path(
        "proposals/<int:proposal_id>/cancel/",
        views.calendar_proposal_cancel,
        name="calendar-proposal-cancel",
    ),
    path(
        "admin/users/<int:user_id>/nextcloud-account/",
        views.admin_user_calendar_account,
        name="admin-user-calendar-account",
    ),
    path(
        "admin/users/<int:user_id>/nextcloud-account/check/",
        views.admin_user_calendar_account_check,
        name="admin-user-calendar-account-check",
    ),
]
