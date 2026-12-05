from django.contrib.auth import get_user_model
from django.utils.translation import gettext_lazy as _
from rest_framework.response import Response
from rest_framework import (
    status,
    generics,
    permissions,
    views
)

from apps.api.v1.account.serializers.serializer import (
    UserLikedTrackCreateSerializer,
    UserSerializer
)
from apps.api.v1.account.selectors import get_user_all
from apps.api.v1.account.schemas import (
    USER_FOLLOWING, 
    USER_FOLLOWING_BY_ID, 
    USER_LIKED_SONGS, 
    USER_PLAYLIST, 
    USER_PLAYLIST_BY_ID, 
    USER_PLAYLIST_TRACK, 
    USER_PLAYLIST_TRACK_BY_ID, 
    USER_VIEW
)
from apps.api.v1.account.services import (
    create_user_following, 
    create_user_playlist, 
    delete_user_following, 
    delete_user_playlist_by_id, 
    delete_user_playlist_track_by_id, 
    delete_user_liked_track_by_id,
    add_user_liked_track,
    get_user_following,
    get_user_liked_track, 
    get_user_playlist, 
    get_user_playlist_by_id,
    update_user_playlist_by_id,
    user_add_track_playlist,
)

User = get_user_model()


@USER_VIEW
class UserView(generics.RetrieveUpdateAPIView):
    permission_classes = (permissions.IsAuthenticated,)
    queryset = get_user_all()
    serializer_class = UserSerializer

    def get_object(self):
        return self.request.user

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
        data = get_user_liked_track(request)
        return Response(data)

    def post(self, request):
        serializer = UserLikedTrackCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        add_user_liked_track(
            request,
            serializer.validated_data.get('track_id')
        )
        return Response(status=status.HTTP_200_OK)

@USER_LIKED_SONGS
class UserLikedTrackByIDView(views.APIView):
    permission_classes = (permissions.IsAuthenticated,)

    def delete(self, request, track_id):
        delete_user_liked_track_by_id(request, track_id)
        return Response(status=status.HTTP_204_NO_CONTENT)
        