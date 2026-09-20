from django.urls import include, path


urlpatterns = [
    path("api/auth/", include("accounts.urls")),
    path("api/assistant/", include("assistant.urls")),
    path("api/chat/", include("chat.urls")),
    path("api/knowledge/", include("knowledge.urls")),
]

