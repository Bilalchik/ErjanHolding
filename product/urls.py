from django.urls import path
from . import views

urlpatterns = [
    path('', views.index_view, name='index'),
    path('detail/<int:estate_pk>/', views.estate_detail_view, name='detail'),

    path('estate_list/', views.estate_list_view, name='estate_list'),

    # Likes
    path('estate_like/<int:estate_id>/', views.user_estate_like_view, name='estate_like'),
    path('favorite_list/', views.favorite_list_view, name='favorite_list'),

    # Feedbacks
    path('feedback/<int:estate_pk>/create/', views.user_estate_feedback_view, name='feedback_create'),
    path('feedback/response/<int:feedback_id>/create/', views.user_feedback_response_view, name='feedback_response'),

    # Basket
    path('basket/product-<int:estate_pk>/add/', views.add_product_basket_view, name='basket_product_add'),
    path('basket/products/', views.basket_product_list_view, name='basket_product_list')
]
