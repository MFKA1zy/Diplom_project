from django.urls import path

from .views import (
    csrf_token_view,
    demo_dataset_detail_view,
    demo_dataset_list_view,
    login_view,
    logout_view,
    register_view,
    session_view,
)

urlpatterns = [
    path('auth/csrf/', csrf_token_view, name='csrf-token'),
    path('auth/session/', session_view, name='auth-session'),
    path('auth/register/', register_view, name='auth-register'),
    path('auth/login/', login_view, name='auth-login'),
    path('auth/logout/', logout_view, name='auth-logout'),
    path('datasets/', demo_dataset_list_view, name='demo-dataset-list'),
    path('datasets/<int:dataset_id>/', demo_dataset_detail_view, name='demo-dataset-detail'),
]
