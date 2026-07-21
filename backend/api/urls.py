from django.urls import path

from . import views

urlpatterns = [
    path("trips/", views.create_trip, name="create-trip"),
    path("geocode/", views.geocode_search, name="geocode-search"),
    path("reverse-geocode/", views.reverse_geocode, name="reverse-geocode"),
    path("health/", views.health, name="health"),
]
