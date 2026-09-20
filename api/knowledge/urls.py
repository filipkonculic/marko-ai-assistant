from django.urls import path

from knowledge import views


urlpatterns = [
    path("groups/", views.group_list, name="group-list"),
    path("documents/", views.document_list, name="document-list"),
    path(
        "documents/<int:document_id>/",
        views.document_detail,
        name="document-detail",
    ),
    path(
        "documents/<int:document_id>/versions/",
        views.document_version_list,
        name="document-version-list",
    ),
    path(
        "document-versions/<int:version_id>/ingest/",
        views.ingest_document_version_view,
        name="document-version-ingest",
    ),
]
