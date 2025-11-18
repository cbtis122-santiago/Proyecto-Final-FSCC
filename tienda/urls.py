from django.urls import path
from . import views
from django.contrib.auth import views as auth_views

urlpatterns = [
    path('', views.index, name='index'),
    
    path('register/', views.register, name='register'),
    path('login/', auth_views.LoginView.as_view(
        template_name='tienda/login.html'
    ), name='login'),
    path('logout/', auth_views.LogoutView.as_view(
        next_page='index'
    ), name='logout'),
    
    path('mi-cuenta/', views.mi_cuenta, name='mi_cuenta'),
    
    path('cart/', views.view_cart, name='view_cart'),
    path('cart/add/', views.add_to_cart, name='add_to_cart'),
    path('cart/update/', views.update_cart, name='update_cart'),
    path('cart/remove/', views.remove_from_cart, name='remove_from_cart'),
    
    path('checkout/', views.checkout, name='checkout'),
    path('order-confirmation/', views.order_confirmation, name='order_confirmation'),
]