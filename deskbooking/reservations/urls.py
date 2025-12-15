from django.urls import path
from . import views

app_name = 'reservations'

urlpatterns = [
    path('', views.index, name='index'),
    path('reserve/<str:desk_code>/', views.reserve_desk, name='reserve_desk'),
    path("confirm/<uuid:token>/", views.confirm_reservation, name='confirm'),
    path("checkin/<uuid:token>/", views.checkin_reservation, name='checkin'),
]

