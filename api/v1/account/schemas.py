from rest_framework import serializers
from drf_spectacular.utils import (
    extend_schema,
    OpenApiResponse,
    OpenApiExample
)
from django.utils.translation import gettext_lazy as _
from django_countries.fields import CountryField

from api.v1.account.serializers.serializer import UserSerializer
from api.v1.account.serializers.auth import (
    CustomTokenObtainPairSerializer, 
    CustomTokenRefreshSerializer,
    UserRegisterSerializer
)


class SchemaResponseSerializer(serializers.Serializer):
    detail = serializers.CharField()
    code = serializers.CharField()

class TokenObtainPairResponseSerializer(serializers.Serializer):
    access = serializers.CharField()
    refresh = serializers.CharField()

class TokenRefreshResponseSerializer(serializers.Serializer):
    access = serializers.CharField()

class UserResponseSerializer(serializers.Serializer):
    first_name = serializers.CharField()
    last_name = serializers.CharField()
    username = serializers.CharField()
    email = serializers.EmailField()
    premium = serializers.BooleanField()
    language = CountryField()

class PasswordResetResponse(serializers.Serializer):
    status = serializers.CharField()

class PasswordResetErrorResponse(serializers.Serializer):
    detail = serializers.CharField()

LOGIN_SCHEMA = extend_schema(
    tags=['User Authentication'],
    summary=_('Login to your account'),
    description=_('Authenticates the user and validates their device and fingerprint before issuing access and refresh tokens'),
    request=CustomTokenObtainPairSerializer,
    responses={
        200: OpenApiResponse(
            response=TokenObtainPairResponseSerializer,
            description=_('Login successful'),
            examples=[
                OpenApiExample(
                    name=_('Login successful'),
                    value=dict(
                        access='access_token',
                        refresh='refresh_token'
                    ),
                    response_only=True
                )
            ]
        ),
        401: OpenApiResponse(
            response=SchemaResponseSerializer,
            description=_('Login failed'),
            examples=[
                OpenApiExample(
                    name=_('No active user account found'),
                    value=dict(
                        detail=_('Login failed'),
                        code='no_active_account'
                    ),
                    response_only=True
                ),
                OpenApiExample(
                    name=_('Login failed'),
                    value=dict(
                        detail=_('Login failed'),
                        code='login_failed'
                    ),
                    response_only=True
                )
            ]
        ),
    }
)
TOKEN_REFRESH = extend_schema(
    tags=['User Authentication'],
    summary=_('Reset access token'),
    description=_('Updates an expired access token using a valid refresh token'),
    request=CustomTokenRefreshSerializer,
    responses={
        200: OpenApiResponse(
            response=TokenRefreshResponseSerializer,
            description=_('Token reset completed successfully'),
            examples=[
                OpenApiExample(
                    name=_('Token updated successfully'),
                    value=dict(
                        access=_('access_token'),
                    ),
                    response_only=True
                )
            ]
        ),
        401: OpenApiResponse(
            response=SchemaResponseSerializer,
            description=_('Token reset failed'),
            examples=[
                OpenApiExample(
                    name=_('Invalid refresh token'),
                    value=dict(
                        detail=_('Token is invalid or expired'),
                        code=_('token_not_valid')
                    ),
                    response_only=True
                )
            ]
        )
    }
)
USER_REGISTER = extend_schema(
    tags=['User Authentication'],
    summary=_('Create an account'),
    description=_('It creates a new user account using the provided registration information'),
    request=UserRegisterSerializer,
    responses={
        201: OpenApiResponse(
            description=_('Registration completed successfully'),
        ),
        500: OpenApiResponse(
            response=SchemaResponseSerializer,
            description=_('Registration was unsuccessful'),
            examples=[
                OpenApiExample(
                    name=_('Account registration failed'),
                    value=dict(
                        detail=_('Registration was unsuccessful'),
                        code='registration_failed'
                    ),
                    response_only=True
                )
            ]
        )
    }
)
USER_ACTIVATION = extend_schema(tags=['User Authentication'])
USER_VIEW = extend_schema(
    tags=['User Information'],
    summary=_('User account information'),
    description=_('Retrieves, Updates the authenticated users information'),
    request=UserSerializer,
    responses={
        200: OpenApiResponse(
            response=UserResponseSerializer,
            description=_('User information was successfully retrieved'),
            examples=[
                OpenApiExample(
                    name=_('Successful retrieval of user account information'),
                    value=dict(
                        first_name='user_firstname',
                        last_name='user_lastname',
                        username='user_username',
                        email='user_email',
                        premium='user_premium'
                    ),
                    response_only=True
                )
            ]
        ),
        401: OpenApiResponse(
            SchemaResponseSerializer,
            description=_('Failed to retrieve user information'),
            examples=[
                OpenApiExample(
                    name=_('Failed to retrieve user account information'),
                    value=dict(
                        detail=_('Authentication credentials were not provided.'),
                        code='not_authenticated'
                    ),
                    response_only=True
                )
            ]
        )
    }
)
USER_LOGOUT = extend_schema(
    tags=['User Authentication'],
    summary=_('Logout account'),
    description=_('Invalidates the current refresh token and securely logs the user out'),
    responses={
        204: OpenApiResponse(
            description=_('Account logged out successfully'),
        ),
        500: OpenApiResponse(
            response=SchemaResponseSerializer,
            description=_('Failed to logout of the account'),
            examples=[
                OpenApiExample(
                    name=_('Account logout failed'),
                    value=dict(
                        detail=_('Logging out failed'),
                        code='logout_failed'
                    ),
                    response_only=True
                )
            ]
        )
    }
)
USER_CHANGE_PASSWORD = extend_schema(tags=['User Authentication'])
USER_RESET_PASSWORD_VALIDATE_TOKEN = extend_schema(
    tags=['User Authentication'],
    summary=_('Password reset token verification'),
    responses={
        200: OpenApiResponse(
            response=PasswordResetResponse,
            description=_('Password reset token is valid'),
            examples=[
                OpenApiExample(
                    name=_('Token is valid'),
                    value=dict(status='OK'),
                    response_only=True
                )
            ]
        ),
        404: OpenApiResponse(
            description=_('Password reset token is invalid'),
            response=PasswordResetErrorResponse,
            examples=[
                OpenApiExample(
                    name=_('Token is invalid'),
                    value=dict(detail='The OTP password entered is not valid. Please check and try again.'),
                    response_only=True
                )
            ]
        )
    }
)
USER_RESET_PASSWORD_CONFIRM = extend_schema(
    tags=['User Authentication'],
    summary=_('Confirm password reset'),
    responses={
        200: OpenApiResponse(
            response=PasswordResetResponse,
            description=_('Password reset successfully'),
            examples=[
                OpenApiExample(
                    name=_('Password reset successful'),
                    value=dict(status='OK'),
                    response_only=True
                )
            ]
        ),
        404: OpenApiResponse(
            PasswordResetResponse,
            description=_('Password reset failed'),
            examples=[
                OpenApiExample(
                    name=_('Password reset failed'),
                    value=dict(detail='The OTP password entered is not valid. Please check and try again.'),
                    response_only=True
                )
            ]
        )
    }
)
USER_RESET_PASSWORD_REQUEST_TOKEN = extend_schema(
    tags=['User Authentication'],
    summary=_('Password reset request'),
    responses={
        200: OpenApiResponse(
            response=PasswordResetResponse,
            description=_('Submit password reset form'),
            examples=[
                OpenApiExample(
                    name=_('Password reset form submitted successfully'),
                    value=dict(status='OK'),
                    response_only=True
                )
            ]
        )
    }
)
USER_SEND_EMAIL_RESTORE_ACCOUNT = extend_schema(tags=['User Authentication'])
USER_RESTORE_ACCOUNT = extend_schema(tags=['User Authentication'])
USER_REMOVE_ACCOUNT = extend_schema(tags=['User Authentication'])
USER_REMOVE_ACCOUNT_CONFIRM = extend_schema(tags=['User Authentication'])
USER_FOLLOWING = extend_schema(tags=['User Followings'])
USER_FOLLOWING_BY_ID = extend_schema(tags=['User Followings'])
USER_PLAYLIST = extend_schema(tags=['User Playlists'])
USER_PLAYLIST_BY_ID = extend_schema(tags=['User Playlists'])
USER_PLAYLIST_FOLDER = extend_schema(tags=['User Playlist Folders'])
USER_PLAYLIST_FOLDER_BY_ID = extend_schema(tags=['User Playlist Folders'])
USER_PLAYLIST_FOLDER_PLAYLIST = extend_schema(tags=['User Playlist Folders'])
USER_PLAYLIST_FOLDER_SUBFOLDERS = extend_schema(tags=['User Playlist Folders'])
USER_PLAYLIST_TRACK_BY_ID = extend_schema(tags=['User Playlists'])
USER_PLAYLIST_TRACK = extend_schema(tags=['User Playlists'])
USER_LIKED_TRACKS = extend_schema(tags=['User Liked Tracks'])