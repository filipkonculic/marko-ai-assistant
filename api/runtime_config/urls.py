from django.urls import path

from runtime_config import views


urlpatterns = [
    path("llm-endpoints/", views.llm_endpoint_list, name="llm-endpoint-list"),
    path(
        "llm-endpoints/<int:endpoint_id>/",
        views.llm_endpoint_detail,
        name="llm-endpoint-detail",
    ),
    path(
        "llm-endpoints/<int:endpoint_id>/check/",
        views.llm_endpoint_check,
        name="llm-endpoint-check",
    ),
    path(
        "embedding-models/",
        views.embedding_model_list,
        name="embedding-model-list",
    ),
    path(
        "embedding-models/<int:model_id>/",
        views.embedding_model_detail,
        name="embedding-model-detail",
    ),
    path(
        "reranker-models/",
        views.reranker_model_list,
        name="reranker-model-list",
    ),
    path(
        "reranker-models/<int:model_id>/",
        views.reranker_model_detail,
        name="reranker-model-detail",
    ),
    path("functionalities/", views.functionality_list, name="functionality-list"),
    path(
        "functionalities/<slug:functionality_code>/",
        views.functionality_detail,
        name="functionality-detail",
    ),
    path("profiles/", views.profile_list, name="profile-list"),
    path(
        "profiles/<int:profile_id>/",
        views.profile_detail,
        name="profile-detail",
    ),
    path(
        "profiles/<int:profile_id>/draft/",
        views.profile_draft,
        name="profile-draft",
    ),
    path("revisions/", views.revision_list, name="revision-list"),
    path(
        "revisions/<int:revision_id>/",
        views.revision_detail,
        name="revision-detail",
    ),
    path(
        "revisions/<int:revision_id>/validate/",
        views.revision_validate,
        name="revision-validate",
    ),
    path(
        "revisions/<int:revision_id>/impact/",
        views.revision_impact,
        name="revision-impact",
    ),
    path(
        "revisions/<int:revision_id>/activate/",
        views.revision_activate,
        name="revision-activate",
    ),
    path(
        "revisions/<int:revision_id>/activation-status/",
        views.revision_activation_status,
        name="revision-activation-status",
    ),
    path(
        "revisions/<int:revision_id>/recover-activation/",
        views.revision_activation_recover,
        name="revision-activation-recover",
    ),
]
