from django.urls import path

from api.v1.account.api_views import view as api_user_views
from api.v1.account.urls.auth import authentication_urls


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
        'user/playlist/<str:playlist_id>/collaborator/',
        api_user_views.UserPlaylistCollaborator.as_view(),
        name='user-playlist-collaborator'
    ),
    path(
        'user/playlist-folder/',
        api_user_views.UserPlaylistFolderView.as_view(),
        name='user-playlist-folders-account'
    ),
    path(
        'user/playlist-folder/<str:folder_id>/',
        api_user_views.UserPlaylistFolderByIDView.as_view(),
        name='user-playlist-folder-by-id-account'
    ),
    path(
        'user/playlist-folder/<str:folder_id>/playlist/<str:playlist_id>/',
        api_user_views.UserPlaylistFolderPlaylistByIDView.as_view(),
        name='user-playlist-folder-playlist'
    ),
    path(
        'user/playlist-folder/<str:folder_id>/subfolder/',
        api_user_views.UserPlaylistFolderSubfolderByIDView.as_view(),
        name='user-playlist-folder-subfolders-account'
    ),
    path(
        'user/playlist-folder/<str:folder_id>/subfolder/<str:subfolder_id>/',
        api_user_views.UserPlaylistSubfolderByIDView.as_view(),
        name='user-playlist-subfolder-by-id-account'
    ),
    path(
        'user/liked-track/',
        api_user_views.UserLikedTrackView.as_view(),
        name='user-liked-track-account'
    ),
    path(
        'user/liked-track/<str:track_id>/',
        api_user_views.UserLikedTrackByIDView.as_view(),
        name='user-liked-track-by-id-account'
    )
]

urlpatterns = [] + authentication_urls + user_urls
