from django.urls import path
from django.contrib.auth import views as auth_views
from . import views

urlpatterns = [
    path('', views.file_list, name='file_list'),
    path('home/', views.home, name='home'),
    path('privacy/', views.privacy, name='privacy'),
    path('terms/', views.terms, name='terms'),
    path('contact/', views.contact, name='contact'),
    path('download/<int:pk>/', views.file_download, name='file_download'),
    path('upload/', views.file_create, name='file_create'),
    path('edit/<int:pk>/', views.file_update, name='file_update'),
    path('delete/<int:pk>/', views.file_delete, name='file_delete'),
    path('register/', views.register, name='register'),
    path('login/', views.user_login, name='login'),
    path('logout/', views.user_logout, name='logout'),

    # Password reset flow (development - emails printed to console)
    path('password-reset/', auth_views.PasswordResetView.as_view(template_name='archive/password_reset_form.html'), name='password_reset'),
    path('password-reset/done/', auth_views.PasswordResetDoneView.as_view(template_name='archive/password_reset_done.html'), name='password_reset_done'),
    path('reset/<uidb64>/<token>/', auth_views.PasswordResetConfirmView.as_view(template_name='archive/password_reset_confirm.html'), name='password_reset_confirm'),
    path('reset/done/', auth_views.PasswordResetCompleteView.as_view(template_name='archive/password_reset_complete.html'), name='password_reset_complete'),
]
