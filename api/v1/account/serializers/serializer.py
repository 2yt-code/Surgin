from django.contrib.auth import get_user_model
from django.utils.translation import gettext_lazy as _
from rest_framework import serializers
from rest_framework.validators import UniqueValidator

from api.v1.account.selectors import get_playlist_all, get_playlist_folder, get_playlist_folder_all
from api.v1.core.artist.models import ArtistFollow
from api.v1.core.artist.serializers import ArtistBasicInformationSerializer
from api.v1.core.track.serializers import TrackBasicInformationSerializer
from api.v1.core.playlist.models import Playlist, PlaylistFolder


User = get_user_model()

class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = [
            'first_name', 
            'last_name', 
            'username', 
            'email',
            'language'
        ]

class UserBasicInformationSerializer(serializers.ModelSerializer):
    id = serializers.UUIDField()
    username = serializers.CharField()

    class Meta:
        model = User
        fields = [
            'id',
            'username'
        ]

class UserFollowingsRetrieveSerializer(serializers.ModelSerializer):
    artist = serializers.SerializerMethodField()

    def get_artist(self, obj):
        artist = obj.artist
        return ArtistBasicInformationSerializer(instance=artist).data

    class Meta:
        model = ArtistFollow
        fields = [
            'artist'
        ]
    
class UserFollowingsCreateSerializer(serializers.Serializer):
    artist_id = serializers.UUIDField()

class UserPlaylistCreateSerializer(serializers.Serializer):
    description = serializers.CharField(
        max_length=300, 
        required=False, 
        allow_blank=True
    )
    baner = serializers.ImageField(
        required=False, 
        allow_null=True
    )
    name = serializers.CharField(
        max_length=50,
        validators=[
            UniqueValidator(
                queryset=get_playlist_all()
            )
        ]
    )

class UserPlaylistByIDRetrieveSerializer(serializers.ModelSerializer):
    owner = serializers.SerializerMethodField()
    collaborators = serializers.SerializerMethodField()
    tracks = serializers.SerializerMethodField()

    def get_owner(self, obj):
        user = obj.owner
        return UserBasicInformationSerializer(
            instance=user
        ).data

    def get_collaborators(self, obj):
        users = obj.collaborators.all()
        return UserBasicInformationSerializer(
            instance=users, 
            many=True
        ).data

    def get_tracks(self, obj):
        tracks = obj.tracks.all()
        return TrackBasicInformationSerializer(
            instance=tracks, 
            many=True
        ).data

    class Meta:
        model = Playlist
        fields = [
            'id', 
            'name',
            'description',
            'baner',
            'owner',
            'collaborators',
            'tracks'
        ]

class UserPlaylistByIDUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Playlist
        fields = [
            'name',
            'description',
            'baner',
            'is_public'
        ]

class UserPlaylistsRetrieveSerializer(serializers.ModelSerializer):
    owner = serializers.SerializerMethodField()
    collaborators = serializers.SerializerMethodField()

    def get_owner(self, obj):
        return UserBasicInformationSerializer(
            instance=obj.owner
        ).data

    def get_collaborators(self, obj):
        return UserBasicInformationSerializer(
            instance=obj.collaborators, many=True
        ).data

    class Meta:
        model = Playlist
        fields = [
            'id',
            'name',
            'baner',
            'owner',
            'collaborators'
        ]

class UserPlaylistFolderCreateSerializer(serializers.ModelSerializer):
    parent_id = serializers.UUIDField(required=False, allow_null=True)
    description = serializers.CharField(max_length=300, required=False, allow_blank=True)
    baner = serializers.ImageField(required=False, allow_null=True)
    name = serializers.CharField(
        max_length=50,
        validators=[
            UniqueValidator(
                queryset=get_playlist_folder_all()
            )])

    class Meta:
        model = PlaylistFolder
        fields = [
            'parent_id',
            'name',
            'description',
            'baner'
        ]

class UserPlaylistFolderByIDUpdateSerializer(serializers.ModelSerializer):
    name = serializers.CharField(max_length=50, required=False)
    description = serializers.CharField(max_length=300, required=False, allow_blank=True)
    baner = serializers.ImageField(required=False, allow_null=True)

    class Meta:
        model = PlaylistFolder
        fields = [
            'name',
            'description',
            'baner'
        ]

class UserPlaylistFolderRetrieveSerializer(serializers.ModelSerializer):
    owner = serializers.SerializerMethodField()

    def get_owner(self, obj):
        return UserBasicInformationSerializer(instance=obj.owner).data

    class Meta:
        model = PlaylistFolder
        fields = [
            'id',
            'name',
            'baner',
            'owner',
        ]

class UserPlaylistFolderByIDRetrieveSerializer(serializers.ModelSerializer):
    owner = serializers.SerializerMethodField()
    parent_id = serializers.UUIDField(read_only=True, allow_null=True)
    playlists = serializers.SerializerMethodField()
    subfolders = serializers.SerializerMethodField()

    def get_owner(self, obj):
        return UserBasicInformationSerializer(instance=obj.owner).data

    def get_playlists(self, obj): # TODO
        playlists = obj.playlists.filter(owner=obj.owner)
        return UserPlaylistsRetrieveSerializer(
            instance=playlists,
            many=True
        ).data

    def get_subfolders(self, obj): # TODO
        subfolders = obj.subfolders.filter(owner=obj.owner)
        return UserPlaylistFolderRetrieveSerializer(
            instance=subfolders,
            many=True
        ).data

    class Meta:
        model = PlaylistFolder
        fields = [
            'id',
            'name',
            'description',
            'baner',
            'owner',
            'parent_id',
            'playlists',
            'subfolders'
        ]

class UserPlaylistTrackByIDCreateSerializer(serializers.Serializer):
    track_id = serializers.UUIDField()

class UserLikedTrackCreateSerializer(serializers.Serializer):
    track_id = serializers.UUIDField()

    class Meta:
        model = Playlist
        fields = [
            'name',
            'description',
            'baner'
        ]