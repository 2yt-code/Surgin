from django.contrib.auth import get_user_model
from django.utils.translation import gettext_lazy as _
from rest_framework import (
    status,
    permissions,
    views
)

from config.response_handler import APIResponseHandler
from api.v1.account.permissions import IsOwnerPlaylist
from api.v1.account.serializers.serializer import UserLikedTrackCreateSerializer
from api.v1.account.selectors import get_playlist
from api.v1.account.schemas import (
    USER_FOLLOWING, 
    USER_FOLLOWING_BY_ID, 
    USER_LIKED_TRACK,
    USER_LIKED_TRACK_BY_ID,
    USER_PLAYLIST, 
    USER_PLAYLIST_BY_ID,
    USER_PLAYLIST_COLLABORATOR_BY_ID, 
    USER_PLAYLIST_FOLDER,
    USER_PLAYLIST_FOLDER_BY_ID,
    USER_PLAYLIST_FOLDER_PLAYLIST_BY_ID,
    USER_PLAYLIST_FOLDER_SUBFOLDER_BY_ID,
    USER_PLAYLIST_FOLDER_SUBFOLDER_BY_ID,
    USER_PLAYLIST_TRACK, 
    USER_PLAYLIST_TRACK_BY_ID, 
    USER_VIEW
)
from api.v1.account.services import (
    add_collaborator_playlist_by_id,
    check_id_format,
    create_user_following, 
    create_user_playlist, 
    delete_user_following, 
    delete_user_playlist_by_id,
    get_user_account,
    update_user_account, 
    update_user_playlist_folder_by_id,
    delete_user_playlist_track_by_id, 
    delete_user_liked_track_by_id,
    add_user_liked_track_by_id,
    get_user_following,
    get_user_liked_track, 
    get_user_playlist, 
    get_user_playlist_by_id,
    get_user_playlist_folder_by_id,
    get_user_playlist_folder_playlist_by_id,
    get_user_playlist_folder_subfolder_by_id,
    get_user_playlist_folders,
    create_user_playlist_folder,
    add_user_playlist_to_folder_by_id,
    create_user_playlist_folder_subfolder_by_id,
    delete_user_playlist_from_folder_by_id,
    delete_user_playlist_folder_subfolder_by_id,
    update_user_playlist_folder_by_id,
    update_user_playlist_by_id,
    user_add_track_playlist_by_id,
)

User = get_user_model()


@USER_VIEW
class UserView(views.APIView):
    permission_classes = (permissions.IsAuthenticated,)

    def get(self, request):
        data = get_user_account(request)
        return APIResponseHandler(
            detail=_('User account retrieved successfully'),
            code='user_account_retrieved_successfully',
            data=data
        )

    def put(self, request):
        data = update_user_account(request)
        return APIResponseHandler(
            detail=_('User account updated successfully'),
            code='user_account_updated_successfully',
            data=data
        )

    def patch(self, request):
        data = update_user_account(request)
        return APIResponseHandler(
            detail=_('User account updated successfully'),
            code='user_account_updated_successfully',
            data=data
        )

@USER_FOLLOWING
class UserFollowingView(views.APIView):
    permission_classes = (permissions.IsAuthenticated,)

    def get(self, request):
        data = get_user_following(request)
        return APIResponseHandler(
            detail=_('User following artist retrieved successfully'),
            code='user_following_retrieved_successfully',
            data=data
        )

    def post(self, request):
        data = create_user_following(request)
        return APIResponseHandler(
            detail=_('User following artist created successfully'),
            code='user_following_created_successfully',
            data=data,
            status=status.HTTP_201_CREATED
        )

@USER_FOLLOWING_BY_ID
class UserFollowingByIDView(views.APIView):
    permission_classes = (permissions.IsAuthenticated,)

    def delete(self, request, artist_id):
        delete_user_following(request, artist_id)
        return APIResponseHandler(
            detail=_('User following artist deleted successfully'),
            code='user_following_deleted_successfully'
        )

@USER_PLAYLIST
class UserPlaylistView(views.APIView):
    permission_classes = (permissions.IsAuthenticated,)
    
    def get(self, request):
        data = get_user_playlist(request)
        return APIResponseHandler(
            detail=_('User playlists retrieved successfully'),
            code='user_playlist_retrieved_successfully',
            data=data
        )

@USER_PLAYLIST_BY_ID
class UserPlaylistByIDView(views.APIView):
    permission_classes = (permissions.IsAuthenticated,)

    def get(self, request, playlist_id):
        data = get_user_playlist_by_id(playlist_id)
        return APIResponseHandler(
            detail=_('User playlist retrieved successfully'),
            code='user_playlist_retrieved_successfully',
            data=data
        )

    def delete(self, request, playlist_id):
        delete_user_playlist_by_id(playlist_id)
        return APIResponseHandler(
            detail=_('User playlist deleted successfully'),
            code='user_playlist_deleted_successfully'
        )

    def put(self, request, playlist_id):
        data = update_user_playlist_by_id(request, playlist_id)
        return APIResponseHandler(
            detail=_('User playlist updated successfully'),
            code='user_playlist_updated_successfully',
            data=data
        )

    def patch(self, request, playlist_id):
        data = update_user_playlist_by_id(request, playlist_id)
        return APIResponseHandler(
            detail=_('User playlist updated successfully'),
            code='user_playlist_updated_successfully',
            data=data
        )

@USER_PLAYLIST_COLLABORATOR_BY_ID
class UserPlaylistCollaborator(views.APIView):
    permission_classes = (
        permissions.IsAuthenticated, 
        IsOwnerPlaylist
    )

    def post(self, request, playlist_id):
        playlist = get_playlist(pk=check_id_format(playlist_id))
        self.check_object_permissions(request, playlist)
        add_collaborator_playlist_by_id(request, playlist_id)
        return APIResponseHandler(
            detail=_('Collaborator added to playlist successfully'),
            code='collaborator_added_successfully',
            status=status.HTTP_201_CREATED
        )

@USER_PLAYLIST_FOLDER
class UserPlaylistFolderView(views.APIView):
    permission_classes = (permissions.IsAuthenticated,)

    def get(self, request):
        data = get_user_playlist_folders(request)
        return APIResponseHandler(
            detail=_('User playlist folders retrieved successfully'),
            code='user_playlist_folders_retrieved_successfully',
            data=data
        )

    def post(self, request):
        data = create_user_playlist_folder(request)
        return APIResponseHandler(
            detail=_('User playlist folder created successfully'),
            code='user_playlist_folder_created_successfully',
            data=data,
            status=status.HTTP_201_CREATED
        )

@USER_PLAYLIST_FOLDER_BY_ID
class UserPlaylistFolderByIDView(views.APIView):
    permission_classes = (permissions.IsAuthenticated,)

    def get(self, request, folder_id):
        data = get_user_playlist_folder_by_id(request, folder_id)
        return APIResponseHandler(
            detail=_('User playlist folder retrieved successfully'),
            code='user_playlist_folder_retrieved_successfully',
            data=data
        )

    def delete(self, request, folder_id):
        update_user_playlist_folder_by_id(request, folder_id)
        return APIResponseHandler(
            detail=_('User playlist folder deleted successfully'),
            code='user_playlist_folder_deleted_successfully'
        )

    def put(self, request, folder_id):
        data = update_user_playlist_folder_by_id(request, folder_id)
        return APIResponseHandler(
            detail=_('User playlist folder updated successfully'),
            code='user_playlist_folder_updated_successfully',
            data=data
        )

    def patch(self, request, folder_id):
        data = update_user_playlist_folder_by_id(request, folder_id)
        return APIResponseHandler(
            detail=_('User playlist folder updated successfully'),
            code='user_playlist_folder_updated_successfully',
            data=data
        )

@USER_PLAYLIST_FOLDER_PLAYLIST_BY_ID
class UserPlaylistFolderPlaylistByIDView(views.APIView):
    permission_classes = (permissions.IsAuthenticated,)

    def get(self, request, folder_id, playlist_id):
        data = get_user_playlist_folder_playlist_by_id(
            request,
            folder_id,
            playlist_id
        )
        return APIResponseHandler(
            detail=_('User playlist folder playlist retrieved successfully'),
            code='user_playlist_folder_playlist_retrieved_successfully',
            data=data
        )

    def post(self, request, folder_id, playlist_id):
        data = add_user_playlist_to_folder_by_id(
            request,
            folder_id,
            playlist_id
        )
        return APIResponseHandler(
            detail=_('User playlist added to folder successfully'),
            code='user_playlist_added_to_folder_successfully',
            data=data,
            status=status.HTTP_201_CREATED
        )

    def delete(self, request, folder_id, playlist_id):
        delete_user_playlist_from_folder_by_id(request, folder_id, playlist_id)
        return APIResponseHandler(
            detail=_('User playlist removed from folder successfully'),
            code='user_playlist_removed_from_folder_successfully'
        )

@USER_PLAYLIST_FOLDER_SUBFOLDER_BY_ID
class UserPlaylistFolderSubfolderByIDView(views.APIView):
    permission_classes = (permissions.IsAuthenticated,)

    def get(self, request, folder_id):
        data = get_user_playlist_folder_subfolder_by_id(request, folder_id)
        return APIResponseHandler(
            detail=_('User playlist folder subfolder retrieved successfully'),
            code='user_playlist_subfolder_retrieved_successfully',
            data=data
        )

    def post(self, request, folder_id):
        data = create_user_playlist_folder_subfolder_by_id(request, folder_id)
        return APIResponseHandler(
            detail=_('User playlist folder subfolder created successfully'),
            code='user_playlist_subfolder_created_successfully',
            data=data,
            status=status.HTTP_201_CREATED
        )
    
    def delete(self, request, folder_id, subfolder_id):
        delete_user_playlist_folder_subfolder_by_id(request, folder_id, subfolder_id)
        return APIResponseHandler(
            detail=_('User playlist folder subfolder deleted successfully'),
            code='user_playlist_subfolder_deleted_successfully'
        )

@USER_PLAYLIST_FOLDER_SUBFOLDER_BY_ID
class UserPlaylistSubfolderByIDView(views.APIView):
    permission_classes = (permissions.IsAuthenticated,)


@USER_PLAYLIST_TRACK_BY_ID
class UserPlaylistTrackByIDView(views.APIView):
    permission_classes = (permissions.IsAuthenticated,)

    def delete(self, request, playlist_id, track_id):
        delete_user_playlist_track_by_id(playlist_id, track_id)
        return APIResponseHandler(
            detail=_('User playlist track deleted successfully'),
            code='user_playlist_track_deleted_successfully'
        )

@USER_PLAYLIST_TRACK
class UserPlaylistTrackView(views.APIView):
    permission_classes = (permissions.IsAuthenticated,)

    def post(self, request, playlist_id):
        data = user_add_track_playlist_by_id(request, playlist_id)
        return APIResponseHandler(
            detail=_('Track added to playlist successfully'),
            code='user_playlist_track_created_successfully',
            data=data,
            status=status.HTTP_201_CREATED
        )

@USER_LIKED_TRACK
class UserLikedTrackView(views.APIView):
    permission_classes = (permissions.IsAuthenticated,)

    def get(self, request):
        data = get_user_liked_track(request)
        return APIResponseHandler(
            detail=_('User liked tracks retrieved successfully'),
            code='user_liked_tracks_retrieved_successfully',
            data=data
        )

    def post(self, request):
        serializer = UserLikedTrackCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = add_user_liked_track_by_id(
            request,
            serializer.validated_data.get('track_id')
        )
        return APIResponseHandler(
            detail=_('Track liked successfully'),
            code='user_liked_track_created_successfully',
            data=data,
            status=status.HTTP_201_CREATED
        )

@USER_LIKED_TRACK_BY_ID
class UserLikedTrackByIDView(views.APIView):
    permission_classes = (permissions.IsAuthenticated,)

    def delete(self, request, track_id):
        delete_user_liked_track_by_id(request, track_id)
        return APIResponseHandler(
            detail=_('User liked track deleted successfully'),
            code='user_liked_track_deleted_successfully',
            status=status.HTTP_204_NO_CONTENT
        )