from django.urls import path
from . import views

urlpatterns = [
    # Auth
    path('auth/register/', views.register, name='register'),
    path('auth/login/',    views.login,    name='login'),

    # Profile
    path('profile/', views.profile, name='profile'),

    # Fueling
    path('calculate/', views.calculate, name='calculate'),
    path('history/',   views.history,   name='history'),
]
