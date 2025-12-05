from django.urls import path
from . import views

urlpatterns = [
    path('', views.home_view, name='game_home'),
    path('auth/', views.auth_view, name='auth'),
    path('logout/', views.logout_view, name='logout'),
    path('about/', views.about_view, name='about'),
    path('room/', views.room_view, name='game_room'),
    path('api/room-status/', views.room_status_api, name='room_status_api'),
    path('api/roll-dice/', views.roll_dice_api, name='roll_dice_api'),
    path('api/rooms-list/', views.rooms_list_api, name='rooms_list_api'),
]