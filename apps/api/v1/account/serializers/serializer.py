from django.contrib.auth import get_user_model
from django.utils.translation import gettext_lazy as _
from rest_framework import serializers

from apps.api.v1.core.artist.serializers import ArtistBasicInformationSerializer
from apps.api.v1.core.track.serializers import TrackBasicInformationSerializer
from apps.api.v1.core.playlist.models import Playlist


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

class UserBasicInformationSerializer(serializers.Serializer):
    id = serializers.UUIDField()
    username = serializers.CharField()

class UserFollowingsRetrieveSerializer(serializers.Serializer):
    artist = serializers.SerializerMethodField()

    def get_artist(self, obj):
        artist = obj.artist
        return ArtistBasicInformationSerializer(instance=artist).data
    
class UserFollowingsCreateSerializer(serializers.Serializer):
    artist_id = serializers.UUIDField()

class UserPlaylistByIDRetrieveSerializer(serializers.ModelSerializer):
    owner = serializers.SerializerMethodField()
    collaborators = serializers.SerializerMethodField()
    tracks = serializers.SerializerMethodField()

    def get_owner(self, obj):
        user = obj.owner
        return UserBasicInformationSerializer(instance=user).data

    def get_collaborators(self, obj):
        users = obj.collaborators.all()
        return UserBasicInformationSerializer(instance=users, many=True).data

    def get_tracks(self, obj):
        tracks = obj.tracks.all()
        return TrackBasicInformationSerializer(instance=tracks, many=True).data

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
    tracks = serializers.SerializerMethodField()

    def get_owner(self, obj):
        user = obj.owner
        return UserBasicInformationSerializer(instance=user).data

    def get_collaborators(self, obj):
        users = obj.collaborators.all()
        return UserBasicInformationSerializer(instance=users, many=True).data

    def get_tracks(self, obj):
        tracks = obj.tracks.all()
        return TrackBasicInformationSerializer(instance=tracks, many=True).data

    class Meta:
        model = Playlist
        fields = [
            'id',
            'owner',
            'collaborators',
            'name',
            'description',
            'baner',
            'tracks'
        ]

class UserPlaylistTrackByIDCreateSerializer(serializers.Serializer):
    track_id = serializers.UUIDField()

class UserLikedTrackCreateSerializer(serializers.Serializer):
    track_id = serializers.UUIDField()

class UserPlaylistCreateSerializer(serializers.Serializer): # TODO
    name = serializers.CharField(max_length=50)
    description = serializers.CharField(max_length=300)
    baner = serializers.ImageField()