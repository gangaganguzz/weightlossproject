
from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),

    path('signup/', views.signup, name='signup'),
    path('login/', views.user_login, name='login'),
    path('logout/', views.user_logout, name='logout'),

    path('dashboard/', views.weight_list, name='weight_list'),
    path('profile/', views.profile, name='profile'),

    path('add-weight/', views.add_weight, name='add_weight'),
    path('edit-weight/<int:id>/', views.edit_weight, name='edit_weight'),
    path('delete-weight/<int:id>/', views.delete_weight, name='delete_weight'),

    path('weight-loss/', views.weight_loss, name='weight_loss'),
    path('edit-profile/', views.edit_profile, name='edit_profile'),
    path('change-password/', views.change_password, name='change_password'),
]
