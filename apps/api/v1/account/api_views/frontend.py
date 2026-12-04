from django.contrib.auth import get_user_model
from django.utils.translation import gettext_lazy as _
from rest_framework.request import Request
from rest_framework.throttling import UserRateThrottle
from rest_framework.response import Response
from rest_framework_simplejwt.views import TokenViewBase
from rest_framework_simplejwt.exceptions import TokenError, InvalidToken
from rest_framework_simplejwt.settings import api_settings
from django_rest_passwordreset.views import (
    ResetPasswordValidateToken,
    ResetPasswordConfirm, 
    ResetPasswordRequestToken
)
from rest_framework import (
    status,
    generics,
    permissions,
    views
)

from apps.api.v1.core.track.models import TrackPreference
from apps.api.v1.core.track.serializers import TrackBasicInformationSerializer
from apps.api.v1.account.schemas import (
    LOGIN_SCHEMA, 
    TOKEN_REFRESH, 
    USER_ACTIVATION, 
    USER_CHANGE_PASSWORD, 
    USER_FOLLOWING, 
    USER_FOLLOWING_BY_ID, 
    USER_LIKED_SONGS, 
    USER_LOGOUT, 
    USER_PLAYLIST, 
    USER_PLAYLIST_BY_ID, 
    USER_PLAYLIST_TRACK, 
    USER_PLAYLIST_TRACK_BY_ID, 
    USER_REGISTER, 
    USER_RESET_PASSWORD_CONFIRM, 
    USER_RESET_PASSWORD_REQUEST_TOKEN, 
    USER_RESET_PASSWORD_VALIDATE_TOKEN, 
    USER_RESTORE_ACCOUNT,
    USER_SEND_EMAIL_RESTORE_ACCOUNT, 
    USER_VIEW
)
from apps.api.v1.account.selectors import (
    get_device,
    get_user_all
)
from apps.api.v1.account.services import (
    clear_auth_cookie, 
    create_user_following, 
    create_user_playlist, 
    delete_user_following, 
    delete_user_playlist_by_id, 
    delete_user_playlist_track_by_id, 
    get_user_following, 
    get_user_playlist, 
    get_user_playlist_by_id,
    send_restore_account_email, 
    set_access_token, 
    set_auth_cookies, 
    update_user_playlist_by_id,
    user_activation_account,
    user_add_track_playlist,
    user_change_password,
    user_logout,
    user_restore_account
)
from apps.api.v1.account.serializers import (
    UserRegisterSerializer,
    UserSerializer,
    UserActivationAccountSerializer,
    UserSendEmailRestoreAccountSerializer,
    UserRestoreAccountSerializer
)

User = get_user_model()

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

    def post(self, request: Request, *args, **kwargs) -> Response:
        serializer = self.get_serializer(data=request.data)

        try:
            serializer.is_valid(raise_exception=True)
        except TokenError as e:
            raise InvalidToken(e.args[0])

        response = Response(
            dict(
                access=serializer.validated_data.get('refresh'), 
                refresh=serializer.validated_data.get('access')
            ), 
            status=status.HTTP_200_OK
        )

        device_model = get_device(pk=serializer.validated_data.get('device_id'))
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

    def post(self, request: Request, *args, **kwargs) -> Response:
        serializer = self.get_serializer(data=request.data)

        try:
            serializer.is_valid(raise_exception=True)
        except TokenError as e:
            raise InvalidToken(e.args[0])

        response = Response(serializer.validated_data, status=status.HTTP_200_OK)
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
        return Response(status=status.HTTP_201_CREATED)

@USER_ACTIVATION
class UserActivationAccountView(views.APIView):
    def post(self, request):
        serializer = UserActivationAccountSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user_activation_account(
            uidb64=serializer.validated_data.get('uid'),
            token=serializer.validated_data.get('token'),
        )
        return Response(status=status.HTTP_200_OK)

@USER_VIEW
class UserView(generics.RetrieveUpdateAPIView):
    permission_classes = (permissions.IsAuthenticated,)
    queryset = get_user_all()
    serializer_class = UserSerializer

    def get_object(self):
        return self.request.user

@USER_LOGOUT
class UserLogoutView(views.APIView):
    permission_classes = (permissions.IsAuthenticated,)

    def post(self, request):
        user_logout(request)
        response = Response(status=status.HTTP_204_NO_CONTENT)
        clear_auth_cookie(response=response)
        return response

@USER_CHANGE_PASSWORD
class UserChangePasswordView(views.APIView):
    permission_classes = (permissions.IsAuthenticated,)

    def patch(self, request):
        user_change_password(request)
        return Response(status=status.HTTP_200_OK)

@USER_SEND_EMAIL_RESTORE_ACCOUNT
class UserSendEmailRestoreAccountView(views.APIView):    
    def post(self, request):
        serializer = UserSendEmailRestoreAccountSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        send_restore_account_email(email=serializer.validated_data.get('email'))
        return Response(status=status.HTTP_200_OK)

@USER_RESTORE_ACCOUNT
class UserRestoreAccountView(views.APIView):
    def post(self, request):
        serializer = UserRestoreAccountSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user_restore_account(
            uidb64=serializer.validated_data.get('uid'),
            token=serializer.validated_data.get('token')
        )
        return Response(status=status.HTTP_200_OK)

@USER_FOLLOWING
class UserFollowingView(views.APIView):
    permission_classes = (permissions.IsAuthenticated,)

    def get(self, request):
        data = get_user_following(request)
        return Response(data)
    
    def post(self, request):
        create_user_following(request)
        return Response(status=status.HTTP_200_OK)

@USER_FOLLOWING_BY_ID
class UserFollowingByIDView(views.APIView):
    permission_classes = (permissions.IsAuthenticated,)

    def delete(self, request, artist_id):
        delete_user_following(request, artist_id)
        return Response(status=status.HTTP_200_OK)

@USER_PLAYLIST
class UserPlaylistView(views.APIView):
    permission_classes = (permissions.IsAuthenticated,)
    
    def get(self, request):
        data = get_user_playlist(request)
        return Response(data)
    
    def post(self, request):
        create_user_playlist(request)
        return Response(status=status.HTTP_201_CREATED)
    
@USER_PLAYLIST_BY_ID
class UserPlaylistByIDView(views.APIView):
    permission_classes = (permissions.IsAuthenticated,)

    def get(self, request, playlist_id):
        data = get_user_playlist_by_id(playlist_id)
        return Response(data)
    
    def delete(self, request, playlist_id):
        delete_user_playlist_by_id(playlist_id)
        return Response(status=status.HTTP_204_NO_CONTENT)
    
    def put(self, request, playlist_id):
        data = update_user_playlist_by_id(request, playlist_id)
        return Response(data)
    
    def patch(self, request, playlist_id):
        data = update_user_playlist_by_id(request, playlist_id)
        return Response(data)
    
@USER_PLAYLIST_TRACK_BY_ID
class UserPlaylistTrackByIDView(views.APIView):
    permission_classes = (permissions.IsAuthenticated,)

    def delete(self, request, playlist_id, track_id):
        delete_user_playlist_track_by_id(playlist_id, track_id)
        return Response(status=status.HTTP_204_NO_CONTENT)
    
@USER_PLAYLIST_TRACK
class UserPlaylistTrackView(views.APIView):
    permission_classes = (permissions.IsAuthenticated,)

    def post(self, request, playlist_id):
        user_add_track_playlist(request, playlist_id)
        return Response(status=status.HTTP_200_OK)
        
@USER_LIKED_SONGS
class UserLikedTrackView(views.APIView):
    permission_classes = (permissions.IsAuthenticated,)

    def get(self, request):
        user = request.user
        track_preferences = TrackPreference.objects.filter(
            liked=user
        ).select_related('track')
        tracks = [track_preference.track for track_preference in track_preferences]
        serializer = TrackBasicInformationSerializer(instance=tracks, many=True)
        return Response(serializer.data)