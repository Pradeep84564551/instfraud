from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('signup/', views.signup_view, name='signup'),
    path('post/new/', views.post_create, name='post_create'),
    path('reels/', views.reels, name='reels'),
    path('messages/', views.messages_view, name='messages'),
    path('messages/send/', views.send_message, name='send_message'),
    path('profile/<str:username>/', views.profile, name='profile'),
    path('profile/<str:username>/follow-toggle/', views.follow_toggle, name='follow_toggle'),
]

