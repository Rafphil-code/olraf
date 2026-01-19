from django.urls import path
from django.contrib import admin
from . import views

urlpatterns = [
    path('', views.index, name='index'),
    path('sendmail', views.send_email, name='send_email'),
    path('sign_in', views.sign_in, name='sign_in'),
    path('verify_email/<slug:username>', views.verify_email, name="verify_email"),
    path('login', views.login_user, name='login'),
    path('logout', views.logout_user, name='logout'),
    path('products', views.products, name='products'),
    path('cart_all', views.carts, name='carts'),
    #path('products/filter', views.category_show, name='toggle_filters'),
    path('products/add_to_cart/<int:product_id>', views.add_item, name='add_to_cart'),
    path('services', views.services, name='services'),
    path('services/<int:id>', views.get_service_filtered, name='get_service_filtered'),
    path('/payment', views.payment, name="payment"),
    path('payment/callback', views.payment_callback, name="payment_callback")
]
