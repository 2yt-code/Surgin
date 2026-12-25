from django.utils.translation import gettext_lazy as _
from rest_framework_simplejwt.settings import api_settings
from rest_framework_simplejwt.views import TokenViewBase
from rest_framework_simplejwt.exceptions import TokenError, InvalidToken
from rest_framework.request import Request
from rest_framework.throttling import UserRateThrottle
from rest_framework import (
    status,
    generics,
    permissions,
    views
)
from django_rest_passwordreset.views import (
    ResetPasswordValidateToken,
    ResetPasswordConfirm, 
    ResetPasswordRequestToken
)

from config.response_handler import APIResponseHandler
from api.v1.account.utils.fingerprint import scheme_key
from api.v1.account.serializers.auth import (
    UserRegisterSerializer,
    UserActivateAccountSerializer,
    UserActivationAccountConfirmSerializer,
    UserSendEmailRestoreAccountSerializer,
    UserRestoreAccountSerializer,
    UserRemoveAccountConfirmSerializer
)
from api.v1.account.selectors import (
    get_user_all, 
    get_device, 
    get_fingerprint
)
from api.v1.account.services import (
    set_auth_cookies,
    clear_auth_cookie,
    set_access_token,
    send_account_activation_email,
    send_restore_account_email, 
    send_remove_account_email,
    user_activation_account, 
    user_change_password, 
    user_logout, 
    user_restore_account,
    user_remove_account
)
from api.v1.account.schemas import (
    LOGIN_SCHEMA, 
    TOKEN_REFRESH, 
    USER_ACTIVATION, 
    USER_ACTIVATE_ACCOUNT,
    USER_CHANGE_PASSWORD, 
    USER_LOGOUT, 
    USER_REGISTER, 
    USER_RESET_PASSWORD_CONFIRM, 
    USER_RESET_PASSWORD_REQUEST_TOKEN, 
    USER_RESET_PASSWORD_VALIDATE_TOKEN, 
    USER_RESTORE_ACCOUNT, 
    USER_SEND_EMAIL_RESTORE_ACCOUNT,
    USER_REMOVE_ACCOUNT,
    USER_REMOVE_ACCOUNT_CONFIRM
)


@USER_RESET_PASSWORD_VALIDATE_TOKEN
class CustomResetPasswordValidateTokenView(ResetPasswordValidateToken):
    pass

@USER_RESET_PASSWORD_CONFIRM
class CustomResetPasswordConfirmView(ResetPasswordConfirm):
    pass

@USER_RESET_PASSWORD_REQUEST_TOKEN
class CustomResetPasswordRequestTokenView(ResetPasswordRequestToken):
    pass

@LOGIN_SCHEMA
class CustomTokenObtainPairView(TokenViewBase):
    _serializer_class = api_settings.TOKEN_OBTAIN_SERIALIZER

    def post(self, request: Request, *args, **kwargs) -> APIResponseHandler:
        serializer = self.get_serializer(data=request.data)

        try:
            serializer.is_valid(raise_exception=True)
        except TokenError as e:
            raise InvalidToken(e.args[0])

        response = APIResponseHandler(
            detail=_('Login successful'),
            code='login_successful',
            data = dict(
                access=serializer.validated_data.get('refresh'), 
                refresh=serializer.validated_data.get('access')
            )
        )

        device_model = get_device(pk=serializer.validated_data.get('device_id'))
        if not device_model:
            device_model = get_fingerprint(
                key=scheme_key(request)
            ).device

        set_auth_cookies(
            response, 
            serializer.validated_data.get('access'),
            serializer.validated_data.get('refresh'),
            device_model
        )
        return response

@TOKEN_REFRESH
class CustomTokenRefreshView(TokenViewBase):
    throttle_classes = (UserRateThrottle,)
    _serializer_class = api_settings.TOKEN_REFRESH_SERIALIZER

    def post(self, request: Request, *args, **kwargs) -> APIResponseHandler:
        serializer = self.get_serializer(data=request.data)

        try:
            serializer.is_valid(raise_exception=True)
        except TokenError as e:
            raise InvalidToken(e.args[0])

        response = APIResponseHandler(
            detail=_('Token refresh operation was successful'),
            code='refresh_token_successful',
            data=serializer.validated_data
        )
        set_access_token(response, serializer.validated_data.get('access'))

        return response

@USER_REGISTER
class UserRegisterView(generics.CreateAPIView):
    queryset = get_user_all()
    serializer_class = UserRegisterSerializer
    
    def post(self, request):
        serializer = UserRegisterSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return APIResponseHandler(
            detail=_('Register successful'),
            code='register_successful',
            status=status.HTTP_201_CREATED
        )

@USER_ACTIVATION
class UserActivationAccountConfirmView(views.APIView):
    def post(self, request):
        serializer = UserActivationAccountConfirmSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user_activation_account(
            uidb64=serializer.validated_data.get('uid'),
            token=serializer.validated_data.get('token'),
        )
        return APIResponseHandler(
            detail=_('Activation account successful'),
            code='activation_account_successful'
        )

@USER_ACTIVATE_ACCOUNT
class UserActivateAccountView(views.APIView):
    def post(self, request):
        serializer = UserActivateAccountSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        send_account_activation_email(
            email=serializer.validated_data.get('email')
        )
        return APIResponseHandler(
            detail=_('The account activation form was successfully sent, provided the email address is valid'),
            code='sending_activation_form_successful'
        )

@USER_LOGOUT
class UserLogoutView(views.APIView):
    permission_classes = (permissions.IsAuthenticated,)

    def post(self, request):
        user_logout(request)
        response = APIResponseHandler(
            detail=_('Logout successful'),
            code='logout_successful',
            status=status.HTTP_204_NO_CONTENT
        )
        clear_auth_cookie(response=response)
        return response

@USER_CHANGE_PASSWORD
class UserChangePasswordView(views.APIView):
    permission_classes = (permissions.IsAuthenticated,)

    def patch(self, request):
        user_change_password(request)
        return APIResponseHandler(
            detail=_('User password changed successfull'),
            code='user_change_password_successful'
        )

@USER_SEND_EMAIL_RESTORE_ACCOUNT
class UserRestoreAccountView(views.APIView):   
    def post(self, request):
        serializer = UserSendEmailRestoreAccountSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        send_restore_account_email(email=serializer.validated_data.get('email'))
        return APIResponseHandler(
            detail=_('The restore account form was successfully sent, provided the email address is valid'),
            code='sending_restore_account_form_successful'
        )

@USER_RESTORE_ACCOUNT
class UserRestoreAccountConfirmView(views.APIView):
    def post(self, request):
        serializer = UserRestoreAccountSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user_restore_account(
            uidb64=serializer.validated_data.get('uid'),
            token=serializer.validated_data.get('token')
        )
        return APIResponseHandler(
            detail=_('Restore account successful'),
            code='restore_account_succssful'
        )

@USER_REMOVE_ACCOUNT
class UserRemoveAccountView(views.APIView):
    permission_classes = (permissions.IsAuthenticated,)

    def post(self, request):
        send_remove_account_email(user=request.user)
        return APIResponseHandler(
            detail=_('The remove account form was successfully sent, provided the email address is valid'),
            code='sending_remove_account_form_successful'
        )

@USER_REMOVE_ACCOUNT_CONFIRM
class UserRemoveAccountConfirmView(views.APIView):
    permission_classes = (permissions.AllowAny,)

    def post(self, request):
        serializer = UserRemoveAccountConfirmSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user_remove_account(
            uidb64=serializer.validated_data.get('uid'),
            token=serializer.validated_data.get('token')
        )
        return APIResponseHandler(
            detail=_('Remove account successful'),
            code='remove_account_successful'
        )
