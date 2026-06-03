from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views_api import GoodViewSet, CartViewSet, RequestViewSet, RegisterView

router = DefaultRouter()
router.register(r'goods', GoodViewSet, basename='goods')
router.register(r'cart', CartViewSet, basename='cart')
router.register(r'requests', RequestViewSet, basename='requests')

urlpatterns = [
    path('api/', include(router.urls)),
    path('api/users/register/', RegisterView.as_view(), name='register'),
]