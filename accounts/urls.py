from django.urls import path

from . import views

urlpatterns = [
    path('', views.login_view, name='login'),
    path('login/', views.login_view, name='login_page'),
    path('register/', views.register_data, name='register'),
    path('logout/', views.logout_view, name='logout'),
]
