import hmac
import hashlib
from django.conf import settings
from rest_framework.request import Request

from api.v1.account.utils.device import get_device_info

def scheme_key(request: Request):
    device_info = get_device_info(request)
    
    user_agent = device_info.get('user_agent')
    browser = device_info.get('browser')
    platform = device_info.get('platform')
    device_type = device_info.get('device_type')
    key = create_hash(f'{user_agent}:{browser}:{platform}:{device_type}')

    return key
    
def create_hash(user_agent: str):
    return hmac.new(
        settings.SECRET_KEY.encode(),
        user_agent.encode(),
        hashlib.sha256
    ).hexdigest()