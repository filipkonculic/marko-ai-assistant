from django.urls import include, path

urlpatterns = [
    path("api/auth/", include("accounts.urls")),
    path("api/chat/", include("chat.urls")),
    path("api/knowledge/", include("knowledge.urls")),
    path("api/runtime-config/", include("runtime_config.urls")),
    path("api/scheduling/", include("scheduling.urls")),
]
