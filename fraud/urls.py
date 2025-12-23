from django.urls import path
from . import views

urlpatterns = [
    path('analyze/<int:post_id>/', views.analyze_post, name='fraud_analyze_post'),
    path('analyze-user/<str:username>/', views.analyze_user, name='fraud_analyze_user'),
    path('analyze-all-posts/', views.analyze_all_posts, name='fraud_analyze_all_posts'),
]

