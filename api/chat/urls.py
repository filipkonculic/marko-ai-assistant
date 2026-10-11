from django.urls import path

from chat import views


urlpatterns = [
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
]
