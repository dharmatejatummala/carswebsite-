from django.urls import path
from . import views

urlpatterns = [
    # Pages
    path('',              views.home,       name='home'),
    path('about/',        views.about,      name='about'),
    path('services/',     views.services,   name='services'),
    path('contact/',      views.contact,    name='contact'),

    # Cars
    path('cars/',             views.car_list,   name='car_list'),
    path('cars/<int:pk>/',    views.car_detail, name='car_detail'),

    # Favorites
    path('cars/<int:pk>/favorite/', views.toggle_favorite, name='toggle_favorite'),
    path('wishlist/',               views.favorites,        name='favorites'),

    # Auth
    path('register/', views.register,   name='register'),
    path('login/',    views.user_login, name='login'),
    path('logout/',   views.user_logout, name='logout'),
    path('profile/',  views.profile,    name='profile'),

    # Dashboard
    path('dashboard/', views.dashboard, name='dashboard'),
]
