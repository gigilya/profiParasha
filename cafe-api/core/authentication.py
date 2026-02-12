from rest_framework import authentication, exceptions 
from django.contrib.auth import get_user_model 
import jwt 
from django.conf import settings 
 
User = get_user_model() 
 
class JWTAuthentication(authentication.BaseAuthentication): 
    def authenticate(self, request): 
        auth_header = request.headers.get('Authorization') 
        if not auth_header: 
            return None 
        try: 
            prefix, token = auth_header.split(' ') 
            if prefix.lower() != 'bearer': 
                return None 
        except ValueError: 
            return None 
        try: 
            payload = jwt.decode(token, settings.SECRET_KEY, algorithms=['HS256']) 
            user = User.objects.get(id=payload['user_id']) 
        except: 
            return None 
        return (user, None) 
