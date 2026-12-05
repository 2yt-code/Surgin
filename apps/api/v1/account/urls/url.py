from django.urls import path

from apps.api.v1.account.api_views import view as api_user_views
from apps.api.v1.account.urls.auth import authentication_urls


app_name = 'account'

user_urls = [
    path(
        'user/',
        api_user_views.UserView.as_view(),
        name='user-account'
    ),
    path(
        'user/following/',
        api_user_views.UserFollowingView.as_view(),
        name='user-followings-account'
    ),
    path(
        'user/following/<str:artist_id>/',
        api_user_views.UserFollowingByIDView.as_view(),
        name='user-followings-by-id-account'
    ),
    path(
        'user/playlist/',
        api_user_views.UserPlaylistView.as_view(),
        name='user-playlists-account'
    ),
    path(
        'user/playlist/<str:playlist_id>/',
        api_user_views.UserPlaylistByIDView.as_view(),
        name='user-playlist-by-id-account'
    ),
    path(
        'user/playlist/<str:playlist_id>/track/',
        api_user_views.UserPlaylistTrackView.as_view(),
        name='user-playlist-track'
    ),
    path(
        'user/playlist/<str:playlist_id>/track/<str:track_id>/',
        api_user_views.UserPlaylistTrackByIDView.as_view(),
        name='user-playlist-by-id-account'
    ),
    path(
        'user/liked-track/',
        api_user_views.UserLikedTrackView.as_view(),
        name='user-liked-track-account'
    ),
    path(
        'user/liked-track/<str:track_id>/',
        api_user_views.UserLikedTrackByIdView.as_view(),
        name='user-liked-track-by-id-account'
    )
]

urlpatterns = [] + authentication_urls + user_urls
