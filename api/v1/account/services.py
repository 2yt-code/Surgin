from django.utils import timezone
from django.db import transaction
from django.contrib.auth import get_user_model
from django.core.mail import send_mail
from django.core.exceptions import ValidationError
from django.conf import settings
from django.utils.translation import gettext_lazy as _
from django.contrib.auth.tokens import default_token_generator
from django.utils.http import urlsafe_base64_decode, urlsafe_base64_encode
from django.utils.encoding import force_bytes
from rest_framework import status
from rest_framework.request import Request
import uuid

from config.response_handler import APIExceptionHandler, APIResponseHandler
from api.v1.account.utils.fingerprint import scheme_key
from api.v1.core.track.serializers.serializer import TrackBasicInformationSerializer
from api.v1.account.paginations import UserPagination
from api.v1.account.models import Device, FingerPrint
from api.v1.account.selectors import get_track
from api.v1.account.serializers.auth import (
    UserChangePasswordSerializer, 
    CustomTokenObtainSerializer
)
from api.v1.account.selectors import (
    create_device, 
    create_fingerprint, 
    create_playlist,
    create_user, 
    get_artist, 
    get_artist_follow,
    get_device_by_all_objects_method_and_filter, 
    get_fingerprint, 
    get_or_create_artist_follow,
    get_or_create_blacklisted_token,
    get_outstanding_token_by_filter_method, 
    get_playlist,
    create_playlist_folder,
    get_playlist_folder,
    get_playlist_folder_by_filter_method,
    get_track_preference,
    get_track_preference_by_filter_method,
    get_user,
    get_user_by_all_objects_method,
    track_preference_get_or_create
)
from api.v1.account.serializers.serializer import (
    UserFollowingsCreateSerializer, 
    UserFollowingsRetrieveSerializer,
    UserPlaylistFolderByIDRetrieveSerializer, 
    UserPlaylistFolderCreateSerializer,
    UserPlaylistFolderRetrieveSerializer,
    UserPlaylistFolderByIDUpdateSerializer,
    UserPlaylistByIDRetrieveSerializer, 
    UserPlaylistByIDUpdateSerializer, 
    UserPlaylistCreateSerializer,
    UserPlaylistTrackByIDCreateSerializer, 
    UserPlaylistsRetrieveSerializer,
    UserPlaylistCollaboratorCreateSerializer,
    UserRetrieveSerializer,
    UserUpdateSerializer
)


ACCESS_TOKEN_MAX_AGE = 20 * 60
REFRESH_TOKEN_MAX_AGE_DEVICE_UUID = 7 * 24 * 60 * 60

User = get_user_model()

def get_user_agent(request: Request):
    return request.META.get('HTTP_USER_AGENT', '')

def get_device_id(request: Request):
    device_id = request.COOKIES.get('device_id')
    if device_id:
        return uuid.UUID(str(device_id))
    else: return None

def check_id_format(id: str):
    try:
        id = uuid.UUID(id)
    except:
        raise APIExceptionHandler(
            detail=_('The ID format is incorrect'),
            code='invalid_id_format',
            status=status.HTTP_400_BAD_REQUEST
        )
    return id

def get_refresh_token(request: Request):
    return request.COOKIES.get('refresh_token')

def get_access_token(request: Request):
    return request.COOKIES.get('access_token')

def clear_auth_cookie(response: APIResponseHandler):
    response.delete_cookie('access_token')
    response.delete_cookie('refresh_token')
    response.delete_cookie('device_id')

def get_client_ip(request: Request):
    x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
    if x_forwarded_for:
        ip = x_forwarded_for.split(',')[0].strip()
    else:
        ip = request.META.get('REMOTE_ADDR')
    return ip

def trust_score_tracker(obj: FingerPrint, status: str):
    if obj.trust_score >= 100: return
    match status:
        # invalid or failed section
        case 'login_failed':
            obj.trust_score -= 0.5
        case 'access_token_invalid':
            obj.trust_score -= 0.1
        case 'refresh_token_invalid':
            obj.trust_score -= 0.3
        case 'delete_account_failed':
            obj.trust_score -= 2
        case 'change_password_failed':
            obj.trust_score -= 1.5
        case 'logout_failed':
            obj.trust_score -= 1
        case 'check_fingerprint_failed':
            obj.trust_score -= 0.3

        # valid or success section
        case 'login_success':
            obj.trust_score += 0.5
        case 'access_token_valid':
            obj.trust_score += 0.1
        case 'refresh_token_valid':
            obj.trust_score += 0.3
        case 'delete_account_success':
            obj.trust_score += 2
        case 'change_password_success':
            obj.trust_score += 1.5
        case 'logout_success':
            obj.trust_score += 1
        case 'check_fingerprint_success':
            obj.trust_score += 0.3

    obj.save(update_fields=['trust_score'])

def set_access_token(response: APIResponseHandler, access_token: str):
    _set_access_cookie(response, access_token)

def _set_access_cookie(response: APIResponseHandler, access_token: str):
    response.set_cookie(
        key='access_token',
        value=str(access_token),
        max_age=ACCESS_TOKEN_MAX_AGE,
        httponly=False,
        samesite='Lax',
        path='/',
    )

def set_auth_cookies(
        response: APIResponseHandler,
        access_token: str, 
        refresh_token: str, 
        device: Device
):
    _set_access_cookie(response, access_token)
    response.set_cookie(
        key='refresh_token',
        value=str(refresh_token),
        max_age=REFRESH_TOKEN_MAX_AGE_DEVICE_UUID,
        httponly=True,
        samesite='Lax',
        path='/',
    )
    response.set_cookie(
        key='device_id',
        value=str(device.pk),
        max_age=REFRESH_TOKEN_MAX_AGE_DEVICE_UUID,
        httponly=True,
        secure=True,
        samesite='Lax',
        path='/',
    )

@transaction.atomic
def check_login_process(request: Request, *args, **kwargs):
    try:
        device_id = get_device_id(request)
        key = scheme_key(request)
        fingerprint_model = get_fingerprint(
            device__pk=device_id,
            key=key
        )
    
        fingerprint_model.last_verified_at = timezone.now()

        device_model = fingerprint_model.device
        device_model.last_seen = timezone.now()
        if not device_model.is_active: raise
        if not (
            get_client_ip(request) == device_model.ip_address or 
            fingerprint_model.trust_score >=50
        ): raise

        user = kwargs.get('user')
        user.last_login = timezone.now()
        user.save(update_fields=['last_login'])

        fingerprint_model.save(update_fields=['last_verified_at'])
        device_model.save(update_fields=['last_seen'])

        return True
    except:
        if fingerprint_model:
            trust_score_tracker(fingerprint_model, status='login_failed')
            fingerprint_model.save(update_fields=['trust_score'])
        return False

@transaction.atomic
def check_fingerprint(request: Request, *args, **kwargs):
    try:
        device_id = get_device_id(request)
        key = scheme_key(request)
        fingerprint_model = get_fingerprint(
            device__pk=device_id,
            key=key
        )    
        fingerprint_model.last_verified_at = timezone.now()

        device_model = fingerprint_model.device
        device_model.last_seen = timezone.now()
        if not device_model.is_active: raise
        if not (
            get_client_ip(request) == device_model.ip_address or 
            fingerprint_model.trust_score >=50
        ): raise

        fingerprint_model.save(update_fields=['last_verified_at'])
        device_model.save(update_fields=['last_seen'])

        if fingerprint_model:
            trust_score_tracker(fingerprint_model, status='check_fingerprint_success')
        return True
    except:
        if fingerprint_model:
            trust_score_tracker(fingerprint_model, status='check_fingerprint_failed')
            fingerprint_model.save(update_fields=['trust_score'])
        return False

def create_paginator(queryset, request: Request):
    paginator = UserPagination()
    page = paginator.paginate_queryset(
            queryset=queryset, 
            request=request
        )
    return page

@transaction.atomic
def login_account(
    user, 
    key: str, 
    device_id: str,
    request: Request,
    data
):
        try:
            fingerprint = get_fingerprint(
                device__user=user,
                key=key
            )
            if not fingerprint:
                raise
            
            if device_id:
                if not fingerprint.device.pk == device_id:
                    if fingerprint:
                        trust_score_tracker(fingerprint, status='login_failed')

                    raise APIExceptionHandler(
                        detail=CustomTokenObtainSerializer.default_error_messages['login_failed'],
                        code='login_failed',
                        errors=dict(
                            detail=_('device_id is not valid'),
                            code='not_valid_device_id'
                        ),
                        status=status.HTTP_401_UNAUTHORIZED
                    )
                
                data['device_id'] = device_id
            else:
                data['device_id'] = fingerprint.device.pk

            login_valid = check_login_process(
                request, 
                user=user, 
                device_id=data.get('device_id')
            )
            if not login_valid: 
                if fingerprint:
                    trust_score_tracker(fingerprint, status='login_failed')

                raise APIExceptionHandler(
                    detail=CustomTokenObtainSerializer.default_error_messages['login_failed'],
                    code='login_failed',
                    errors=dict(
                        detail=_('The user fingerprint analysis operation encountered an issue'),
                        code='fingerprint_validation_error'
                    ),
                    status=status.HTTP_401_UNAUTHORIZED
                )

        except:
            try:
                device_model = create_device(
                    user=user,
                    ip_address=get_client_ip(request),
                    device_name=get_user_agent(request)
                )
                fingerprint = create_fingerprint(
                    device=device_model,
                    key=key
                )
                data['device_id'] = device_model.pk
            except:
                if fingerprint:
                    trust_score_tracker(fingerprint, status='login_failed')

                raise APIExceptionHandler(
                    detail=CustomTokenObtainSerializer.default_error_messages['login_failed'],
                    code='login_failed',
                    errors=dict(
                        detail=_('Error creating user device and fingerprint'),
                        code='fingerprint_and_device_setup_failed'
                    )
                )
        if fingerprint:
            trust_score_tracker(fingerprint, status='login_success')
        return data

def create_user_account(**data):
    try:
        data.pop('confirm_password')
        user = create_user(**data)
        user.set_password(data.get('password'))
        user.is_active = False
        user.save()
        send_activation_email(user)
    except:
        raise APIExceptionHandler(
            detail=_('Registration failed'),
            code='registration_failed',
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )
    return user

def get_user_account(request):
    serializer = UserRetrieveSerializer(instance=request.user)
    return serializer.data

def update_user_account(request):
    serializer = UserUpdateSerializer(
        instance=request.user,
        data=request.data,
        partial=True
    )
    serializer.is_valid(raise_exception=True)
    serializer.save()
    return serializer.validated_data

def get_user_following(request: Request):
    artists = request.user.following.all()
    page = create_paginator(
        queryset=artists, 
        request=request
    )
    serializer = UserFollowingsRetrieveSerializer(
        instance=page, 
        many=True
    )
    return serializer.data

def create_user_following(request: Request):
    serializer = UserFollowingsCreateSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)
    artist = get_artist(pk=serializer.validated_data.get('artist_id'))
    if not artist:
        raise APIExceptionHandler(
            detail=_('Artist not found'),
            code='not_found',
            status=status.HTTP_404_NOT_FOUND
        )
        
    artist_follow = get_or_create_artist_follow(
        user=request.user,
        artist=artist
    )

    serializer = UserFollowingsRetrieveSerializer(instance=artist_follow)
    return serializer.data

def delete_user_following(request: Request, id: str):
    artist_id = check_id_format(id)        
    artist = get_artist(pk=artist_id)
    artist_follow = get_artist_follow(
        user=request.user, 
        artist=artist
    )
    if not artist or not artist_follow:
        raise APIExceptionHandler(
            detail=_('Artist not found'),
            code='not_found',
            status=status.HTTP_404_NOT_FOUND
        )
    artist_follow.delete()
    
def get_user_playlist(request: Request):
    playlists = request.user.owned_playlists.all()
    if not playlists.exists():
        request.user.collaborative_playlists.all()

    page = create_paginator(
        queryset=playlists, 
        request=request, 
    )

    serializer = UserPlaylistsRetrieveSerializer(
        instance=page,
        many=True
    )
    return serializer.data

def create_user_playlist(request: Request):
    serializer = UserPlaylistCreateSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)
    playlist = create_playlist(**serializer.validated_data, owner=request.user)
    request.user.owned_playlists.add(playlist)

    serializer = UserPlaylistByIDRetrieveSerializer(instance=playlist)
    return serializer.data

def get_user_playlist_by_id(playlist_id: str):
    playlist_id = check_id_format(playlist_id)  
    playlist = get_playlist(pk=playlist_id)
    if not playlist:
        raise APIExceptionHandler(
            detail=_('Playlist not found'),
            code='not_found',
            status=status.HTTP_404_NOT_FOUND
        )
    
    serializer = UserPlaylistByIDRetrieveSerializer(instance=playlist)
    return serializer.data

def delete_user_playlist_by_id(playlist_id: str):
    playlist_id = check_id_format(id)
    playlist = get_playlist(pk=playlist_id)
    if not playlist:
        raise APIExceptionHandler(
            detail=_('Playlist not found'),
            code='not_found',
            status=status.HTTP_404_NOT_FOUND
        )
    playlist.delete()

def update_user_playlist_by_id(request: Request, playlist_id: str):
    playlist_id = check_id_format(playlist_id)
    playlist = get_playlist(pk=playlist_id)
    if not playlist:
        raise APIExceptionHandler(
            detail=_('Playlist not found'),
            code='not_found',
            status=status.HTTP_404_NOT_FOUND
        )
    serializer = UserPlaylistByIDUpdateSerializer(
        instance=playlist, 
        data=request.data, 
        partial=True
    )
    serializer.is_valid(raise_exception=True)
    serializer.save()
    return serializer.validated_data

def add_collaborator_playlist_by_id(request: Request, playlist_id: str):
    playlist_id = check_id_format(playlist_id)
    playlist = get_playlist(pk=playlist_id)
    if not playlist_id:
        raise APIExceptionHandler(
            detail=_('Playlist not found'),
            code='not_found',
            status=status.HTTP_404_NOT_FOUND
        )
    serializer = UserPlaylistCollaboratorCreateSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)
    collaborator = get_user(pk=serializer.validated_data.get('user_id'))
    playlist.collaborators.add(collaborator)

def delete_user_playlist_track_by_id(playlist_id, track_id):
    playlist_id = check_id_format(playlist_id)
    track_id = check_id_format(track_id)
    
    playlist = get_playlist(pk=playlist_id)
    track = get_track(pk=track_id)
    if not playlist or not track:
        raise APIExceptionHandler(
            detail=_('Playlist or track not found'),
            code='not_found',
            status=status.HTTP_404_NOT_FOUND
        )
    playlist.tracks.remove(track)

def update_user_playlist_folder_by_id(request: Request, folder_id: str):
    folder_id = check_id_format(folder_id)
    folder = get_playlist_folder(
        pk=folder_id,
        owner=request.user
    )
    if not folder:
        raise APIExceptionHandler(
            detail=_('Playlist folder not found'),
            code='not_found',
            status=status.HTTP_404_NOT_FOUND
        )
    serializer = UserPlaylistFolderByIDUpdateSerializer(
        instance=folder, 
        data=request.data, 
        partial=True
    )
    serializer.is_valid(raise_exception=True)
    serializer.save()
    return serializer.validated_data

def user_add_track_playlist_by_id(request, playlist_id):
    playlist_id = check_id_format(playlist_id)
    playlist = get_playlist(pk=playlist_id)
    if not playlist:
        raise APIExceptionHandler(
            detail=_('Playlist not found'),
            code='not_found',
            status=status.HTTP_404_NOT_FOUND
        )

    serializer = UserPlaylistTrackByIDCreateSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)
    track = get_track(pk=serializer.validated_data.get('track_id'))
    playlist.tracks.add(track)

def get_user_playlist_folders(request: Request):
    folders = get_playlist_folder_by_filter_method(
        owner=request.user
    )
    serializer = UserPlaylistFolderRetrieveSerializer(
        instance=folders,
        many=True
    )
    return serializer.data

def get_user_playlist_folder_by_id(request: Request, folder_id: str):
    folder_id = check_id_format(folder_id)
    folder = get_playlist_folder(pk=folder_id)
    serializer = UserPlaylistFolderByIDRetrieveSerializer(instance=folder)
    return serializer.data

def _get_user_playlist_and_playlist_folder(
    request: Request,
    folder_id: str,
    playlist_id: str
):
    playlist_id = check_id_format(playlist_id)
    folder_id = check_id_format(folder_id)
    
    folder = get_playlist_folder(request, folder_id)
    playlist = get_playlist(pk=playlist_id, owner=request.user)
    if not playlist:
        raise APIExceptionHandler(
            detail=_('Playlist not found'),
            code='not_found',
            status=status.HTTP_404_NOT_FOUND
        )
    return folder, playlist

def add_user_playlist_to_folder_by_id(
    request: Request,
    folder_id: str,
    playlist_id: str
):
    folder, playlist = _get_user_playlist_and_playlist_folder(
        request,
        folder_id,
        playlist_id
    )
    folder.playlists.add(playlist)
    
    serializer = UserPlaylistByIDRetrieveSerializer(instance=playlist)
    return serializer.data

def delete_user_playlist_from_folder_by_id(
    request: Request,
    folder_id: str,
    playlist_id: str
):
    folder, playlist = _get_user_playlist_and_playlist_folder(
        request,
        folder_id,
        playlist_id
    )
    folder.playlists.remove(playlist)

def _create_user_playlist_folder(request: Request, parent=None):
    serializer = UserPlaylistFolderCreateSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)
    data = serializer.validated_data.copy()
    parent_id = data.pop('parent_id', None)

    if parent is None and parent_id:
        parent = get_playlist_folder(
            pk=parent_id,
            owner=request.user
        )
        if not parent:
            raise APIExceptionHandler(
                detail=_('Parent playlist folder not found'),
                code='not_found',
                status=status.HTTP_404_NOT_FOUND
            )
    elif parent is not None and parent_id and parent_id != parent.pk:
        raise APIExceptionHandler(
            detail=_('Parent playlist folder does not match the URL'),
            code='invalid_parent',
            status=status.HTTP_400_BAD_REQUEST
        )

    folder = create_playlist_folder(
        owner=request.user,
        parent=parent,
        **data
    )

    serializer = UserPlaylistFolderByIDRetrieveSerializer(instance=folder)
    return serializer.data

def create_user_playlist_folder(request: Request):
    return _create_user_playlist_folder(request)

def create_user_playlist_folder_subfolder_by_id(request: Request, parent_folder_id: str):
    parent = get_playlist_folder(pk=parent_folder_id)
    return _create_user_playlist_folder(request, parent=parent)

def delete_user_playlist_folder_subfolder_by_id(parent_folder_id: str, subfolder_id: str):
    parent = get_playlist_folder(pk=parent_folder_id)
    subfolder = get_playlist_folder(pk=subfolder_id)
    if subfolder.parent_id != parent.pk:
        raise APIExceptionHandler(
            detail=_('Subfolder not found'),
            code='not_found',
            status=status.HTTP_404_NOT_FOUND
        )
    subfolder.delete()

def get_user_playlist_folder_playlist_by_id(
    request: Request,
    folder_id: str,
    playlist_id: str
):
    folder, playlist = _get_user_playlist_and_playlist_folder(
        request,
        folder_id,
        playlist_id
    )
    if not folder.playlists.filter(pk=playlist.pk).exists():
        raise APIExceptionHandler(
            detail=_('Playlist not found in folder'),
            code='not_found',
            status=status.HTTP_404_NOT_FOUND
        )
    
    serializer = UserPlaylistByIDRetrieveSerializer(instance=playlist)
    return serializer.data

def get_user_playlist_folder_subfolder_by_id(request: Request, folder_id: str):
    folder_id = check_id_format(folder_id)
    folder = update_user_playlist_folder_by_id(request, folder_id)
    subfolders = get_playlist_folder_by_filter_method(
        owner=request.user,
        parent=folder
    )
    serializer = UserPlaylistFolderRetrieveSerializer(
        instance=subfolders,
        many=True
    )
    return serializer.data

def send_activation_email(user):
    _send_account_verification_email(
        user=user,
        subject=_('Activate your account'),
        link_path='/account/activate/{uid}/{token}/'
    )

def user_change_password(request: Request):
    device_id = get_device_id(request)
    key = scheme_key(request)
    fingerprint = get_fingerprint(
        device__pk=device_id,
        key=key
    )    
    serializer = UserChangePasswordSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)
    if serializer.validated_data.get('old_password') != request.user.password:
        if fingerprint:
            trust_score_tracker(fingerprint, status='change_password_failed')

        raise APIExceptionHandler(
            detail=_('The old password does not match the registered password'),
            code='do_not_match_old_password',
            status=status.HTTP_400_BAD_REQUEST
        )
    
    request.user.set_password(serializer.validated_data.get('new_password'))
    request.user.save(update_fields=['password'])
    
    if fingerprint:
        trust_score_tracker(fingerprint, status='change_password_success')

def user_logout(request: Request):
    device_id = get_device_id(request)
    key = scheme_key(request)
    fingerprint = get_fingerprint(
        device__pk=device_id,
        key=key
    )    
    try:
        _blacklist_user_refresh_tokens(request.user)
        get_device_by_all_objects_method_and_filter(
            user=request.user, 
            fingerprint__key=key
        ).delete()

        if fingerprint:
            trust_score_tracker(fingerprint, status='logout_success')

    except:
        if fingerprint:
            trust_score_tracker(fingerprint, status='logout_failed')

        raise APIExceptionHandler(
            detail=_('Logout failed'),
            code='logout_failed',
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )

def _blacklist_user_refresh_tokens(user):
    outstanding_tokens = get_outstanding_token_by_filter_method(user=user)
    for token in outstanding_tokens:
        get_or_create_blacklisted_token(token=token)

def _get_user_from_verification_link(uidb64, token, include_deleted=False):
    if (
        not isinstance(uidb64, str)
        or not uidb64
        or not isinstance(token, str)
        or not token
    ):
        raise APIExceptionHandler(
            detail=_('Invalid link or expiration time has passed'),
            code='invalid_link',
            errors=dict(
                detail=_('The uid and token values ​​failed validation'),
                code='invalid_uid_token_validation'
            ),
            status=status.HTTP_400_BAD_REQUEST
        )

    try:
        uid = urlsafe_base64_decode(uidb64).decode()
        get_user_by_id = (
            get_user_by_all_objects_method if include_deleted else get_user
        )
        user = get_user_by_id(pk=uid)
    except (TypeError, ValueError, ValidationError):
        user = None

    if not user or not default_token_generator.check_token(user, token):
        raise APIExceptionHandler(
            detail=_('Invalid link or expiration time has passed'),
            code='invalid_link',
            errors=dict(
                detail=_('The provided token value is invalid'),
                code='invalid_token'
            ),
            status=status.HTTP_400_BAD_REQUEST
        )

    return user

def user_activation_account(uidb64, token):
    user = _get_user_from_verification_link(uidb64, token)
    get_user_by_all_objects_method(pk=user.pk).activate()

def send_account_activation_email(email):
    user = get_user(email=email)
    if not user:
        return APIResponseHandler(
            detail=_('The account activation form was successfully sent, provided the email address is valid'),
            code='sending_activation_form_successful'
        )

    send_activation_email(user)

def send_restore_account_email(email):
    user = get_user_by_all_objects_method(email=email)
    if not user:
        return APIResponseHandler(
            detail=_('The restore account form was successfully sent, provided the email address is valid'),
            code='sending_restore_account_form_successful'
        )

    _send_account_verification_email(
        user=user,
        subject=_('Restore user account'),
        link_path='/account/restore/{uid}/{token}/'
    )

def send_remove_account_email(user):
    _send_account_verification_email(
        user=user,
        subject=_('Remove user account'),
        link_path='/account/remove/{uid}/{token}/'
    )

def _send_account_verification_email(user, subject, link_path):
    uid = urlsafe_base64_encode(force_bytes(user.pk))
    token = default_token_generator.make_token(user)
    verification_link = (
        f'https://{settings.DOMAIN}'
        f'{link_path.format(uid=uid, token=token)}'
    )

    send_mail(
        subject=subject,
        message=verification_link,
        from_email=settings.EMAIL_HOST_USER,
        recipient_list=[user.email]
    )

def user_remove_account(uidb64, token):
    user = _get_user_from_verification_link(
        uidb64,
        token,
        include_deleted=True
    )
    with transaction.atomic():
        _blacklist_user_refresh_tokens(user)
        get_device_by_all_objects_method_and_filter(user=user).delete()
        get_user_by_all_objects_method(pk=user.pk).soft_delete()

def user_restore_account(uidb64, token):
    user = _get_user_from_verification_link(
        uidb64,
        token,
        include_deleted=True
    )
    get_user_by_all_objects_method(pk=user.pk).restore()

def get_user_liked_track(request):
    track_preferences = get_track_preference_by_filter_method(
        liked=request.user
    ).select_related('track')
    tracks = [track_preference.track for track_preference in track_preferences]
    serializer = TrackBasicInformationSerializer(
        instance=tracks, 
        many=True
    )
    return serializer.data

def add_user_liked_track_by_id(request: Request, track_id):
    track = get_track(pk=track_id)
    if not track:
        raise APIExceptionHandler(
            detail=_('Track not found'),
            code='not_found',
            status=status.HTTP_404_NOT_FOUND
        )

    track_preference, _ = track_preference_get_or_create(track=track)
    track_preference.liked.add(request.user)
    serializer = TrackBasicInformationSerializer(instance=track)
    return serializer.data

def delete_user_liked_track_by_id(request: Request, track_id: str):
    track_id = check_id_format(track_id)
    track = get_track(pk=track_id)
    if not track:
        raise APIExceptionHandler(
            detail=_('Track not found'),
            code='not_found',
            status=status.HTTP_404_NOT_FOUND
        )

    track_preference = get_track_preference(
        track=track,
        liked=request.user
    )
    if not track_preference:
        raise APIExceptionHandler(
            detail=_('Liked track not found'),
            code='not_found',
            status=status.HTTP_404_NOT_FOUND
        )
    track_preference.liked.remove(request.user)