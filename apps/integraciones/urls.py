from django.urls import path

from . import views

urlpatterns = [
    path("calendario/<str:token>.ics", views.calendario_ics, name="calendario_ics"),
]
