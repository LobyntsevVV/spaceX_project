from rest_framework import authentication
from .models import AppUser

def get_demo_user():
    user = AppUser.objects.order_by('id').first()
    if not user:
        user = AppUser.objects.create(name='demo', password='demo')
    return user

class DemoUserAuthentication(authentication.BaseAuthentication):
    def authenticate(self, request):
        user = get_demo_user()
        return (user, None)  # аутентификация успешна всегда