from django.contrib import admin

from api.v1.core.playlist.models import Playlist, PlaylistFolder


admin.site.register(Playlist)
admin.site.register(PlaylistFolder)