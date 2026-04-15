from django.urls import path
from django.contrib.auth import views as auth_views
from . import views
from django.conf import settings

urlpatterns = [
    # URLs existentes
    path('', views.home, name='home'),
    path('search/', views.search_image, name='search'),
    path('upload/', views.upload_video, name='upload_video'),
    path('episodes/', views.episode_list, name='episode_list'),
    path('episodes/view/<int:episode_id>/', views.view_episode, name='view_episode'), 
    path('episodes/edit/<int:episode_id>/', views.edit_episode, name='edit_episode'),
    path('episodes/delete/<int:episode_id>/', views.delete_episode, name='delete_episode'),
    path('feedback/<int:search_id>/<str:is_correct>/', views.feedback, name='feedback'),
    path('register/', views.register, name='register'),
    path('login/', auth_views.LoginView.as_view(template_name='registration/login.html'), name='login'),
    path('logout/', auth_views.LogoutView.as_view(next_page='home'), name='logout'),
    
    # URLs existentes de usuarios
    path('users/', views.user_list, name='user_list'),
    path('users/create/', views.user_create, name='user_create'),
    path('users/edit/<int:user_id>/', views.user_edit, name='user_edit'),
    path('users/delete/<int:user_id>/', views.user_delete, name='user_delete'),
    path('users/toggle-active/<int:user_id>/', views.user_toggle_active, name='user_toggle_active'),
    
    # URLs existentes de AJAX y API
    path('ajax/episodes/', views.ajax_get_episodes, name='ajax_episodes'),
    path('test-api/', views.test_tmdb_api, name='test_api'),

    # Nuevas URLs de API
    path('api/episodes/', views.api_episodes_list, name='api_episodes'),
    path('api/episodes/<int:episode_id>/', views.api_episode_detail, name='api_episode_detail'),
    path('api/search/', views.api_search_frame, name='api_search'),
    path('api/stats/', views.api_stats, name='api_stats'),
]