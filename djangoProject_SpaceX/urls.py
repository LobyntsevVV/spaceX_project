"""
URL configuration for djangoProject_SpaceX project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.2/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path
from lab1 import views
urlpatterns = [
    path('admin/', admin.site.urls),
    path('', views.get_goods, name='orders'),
    path('good/<int:id>/', views.get_good, name='good'),
    path('Starship_delivery/<int:id>/', views.get_request, name='Starship_delivery'),
    path('cart/add/<int:good_id>/', views.add_to_cart, name='add_to_cart'),
    path('request/<int:request_id>/delete/', views.delete_request, name='delete_request'),
]
