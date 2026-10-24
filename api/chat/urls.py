from django.urls import path

from chat import views

urlpatterns = [
    path("feedback/", views.feedback_list, name="feedback-list"),
    path(
        "feedback/<int:feedback_id>/",
        views.feedback_detail,
        name="feedback-detail",
    ),
    path("functionalities/", views.functionality_list, name="functionality-list"),
    path("conversations/", views.conversation_list, name="conversation-list"),
    path(
        "conversations/<int:conversation_id>/",
        views.conversation_detail,
        name="conversation-detail",
    ),
    path(
        "conversations/<int:conversation_id>/messages/",
        views.conversation_message_list,
        name="conversation-message-list",
    ),
    path(
        "messages/<int:message_id>/feedback/",
        views.message_feedback_detail,
        name="message-feedback-detail",
    ),
]
