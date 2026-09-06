from django.urls import path

from assistant.views import answer_question


urlpatterns = [
    path("questions/", answer_question, name="answer-question"),
]

