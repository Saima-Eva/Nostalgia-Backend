from django.contrib.auth.backends import BaseBackend
from .models import User, Owner, Overseer # Import your custom user models

class UserBackend(BaseBackend):
    def authenticate(self, request, username=None, password=None):
        try:
            # Try to find user in Owner model first
            user = Owner.objects.get(username=username)
            if user.check_password(password):
                return user
        except Owner.DoesNotExist:
            pass
        
        try:
            # Try to find user in Overseer model
            user = Overseer.objects.get(username=username)
            if user.check_password(password):
                return user
        except Overseer.DoesNotExist:
            pass
        
        return None

    def get_user(self, user_id):
        try:
            return Owner.objects.get(pk=user_id)
        except Owner.DoesNotExist:
            try:
                return Overseer.objects.get(pk=user_id)
            except Overseer.DoesNotExist:
                return None
