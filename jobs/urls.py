from django.urls import path
from . import views

urlpatterns = [
    path('healthcheck/', views.health_check, name='health-check'),
    path('jobs', views.job_list, name='job-list'),
    path('jobs/', views.job_list, name='job-list-slash'),
    path('', views.job_feed_page, name='job-feed-page'),
]