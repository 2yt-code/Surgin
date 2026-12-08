from rest_framework import status
from rest_framework.exceptions import APIException


class NotFoundExecption(APIException):
    status_code = status.HTTP_404_NOT_FOUND

class ValidationExecption(APIException):
    status_code = status.HTTP_400_BAD_REQUEST

class ServerExecption(APIException):
    status_code = status.HTTP_500_INTERNAL_SERVER_ERROR

class AuthenticationExecption(APIException):
    status_code = status.HTTP_401_UNAUTHORIZED