from django.contrib.auth import get_user_model
from django.utils.translation import gettext_lazy as _
from rest_framework import serializers
from rest_framework.validators import UniqueValidator

from api.v1.core.artist.models import ArtistFollow
from api.v1.core.artist.serializers import ArtistBasicInformationSerializer
from api.v1.core.track.serializers import TrackBasicInformationSerializer
from api.v1.core.playlist.models import Playlist, PlaylistFolder
from api.v1.account.selectors import (
    get_playlist_all, 
    get_playlist_folder_all
)


User = get_user_model()

class UserRetrieveSerializer(serializers.ModelSerializer):
    language = serializers.SerializerMethodField()

    def get_language(self, obj):
        return str(obj.language)

    class Meta:
        model = User
        fields = [
            'first_name', 
            'last_name', 
            'username', 
            'email',
            'language',
            'avatar'
        ]

class UserUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = [
            'first_name', 
            'last_name', 
            'username', 
            'email',
            'language',
            'avatar'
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
        serializer = ArtistBasicInformationSerializer(instance=artist)
        return serializer.data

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
        serializer = UserBasicInformationSerializer(
            instance=user
        )
        return serializer.data

    def get_collaborators(self, obj):
        users = obj.collaborators.all()
        serializer = UserBasicInformationSerializer(
            instance=users, 
            many=True
        )
        return serializer.data

    def get_tracks(self, obj):
        tracks = obj.tracks.all()
        serializer = TrackBasicInformationSerializer(
            instance=tracks, 
            many=True
        )
        return serializer.data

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
        serializer = UserBasicInformationSerializer(
            instance=obj.owner
        )
        return serializer.data

    def get_collaborators(self, obj):
        serializer = UserBasicInformationSerializer(
            instance=obj.collaborators, 
            many=True
        )
        return serializer.data

    class Meta:
        model = Playlist
        fields = [
            'id',
            'name',
            'baner',
            'owner',
            'collaborators'
        ]

class UserPlaylistCollaboratorCreateSerializer(serializers.Serializer):
    user_id = serializers.UUIDField()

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
    collaborators = serializers.SerializerMethodField()

    def get_owner(self, obj):
        serializer = UserBasicInformationSerializer(instance=obj.owner)
        return serializer.data

    def get_collaborators(self, obj):
        serializer = UserBasicInformationSerializer(
            instance=obj.collaborators, 
            many=True
        )
        return serializer.data

    class Meta:
        model = PlaylistFolder
        fields = [
            'id',
            'name',
            'baner',
            'owner',
            'collaborators'
        ]

class UserPlaylistFolderByIDRetrieveSerializer(serializers.ModelSerializer):
    owner = serializers.SerializerMethodField()
    parent_id = serializers.UUIDField(read_only=True, allow_null=True)
    playlists = serializers.SerializerMethodField()
    subfolders = serializers.SerializerMethodField()
    collaborators = serializers.SerializerMethodField()

    def get_owner(self, obj):
        serializer = UserBasicInformationSerializer(instance=obj.owner)
        return serializer.data

    def get_collaborators(self, obj):
        serializer = UserBasicInformationSerializer(
            instance=obj.collaborators, 
            many=True
        )
        return serializer.data

    def get_playlists(self, obj):
        playlists = obj.playlists.filter(owner=obj.owner)
        serializer = UserPlaylistsRetrieveSerializer(
            instance=playlists,
            many=True
        )
        return serializer.data

    def get_subfolders(self, obj): # TODO
        subfolders = obj.subfolders.filter(owner=obj.owner)
        serializer = UserPlaylistFolderRetrieveSerializer(
            instance=subfolders,
            many=True
        )
        return serializer.data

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
            'subfolders',
            'collaborators'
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