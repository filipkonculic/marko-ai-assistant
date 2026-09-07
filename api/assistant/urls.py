from django.urls import path

from assistant.views import answer_question


urlpatterns = [
    path("question/", answer_question, name="answer-question"),
]

