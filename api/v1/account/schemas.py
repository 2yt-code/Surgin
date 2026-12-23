from django.utils.translation import gettext_lazy as _
from django_countries.fields import CountryField
from rest_framework import serializers
from drf_spectacular.utils import (
    extend_schema,
    extend_schema_view,
    OpenApiExample,
    OpenApiParameter,
    OpenApiResponse,
    OpenApiTypes,
)

from api.v1.account.serializers.auth import (
    CustomTokenObtainPairSerializer,
    CustomTokenRefreshSerializer,
    UserActivateAccountSerializer,
    UserActivationAccountConfirmSerializer,
    UserChangePasswordSerializer,
    UserRegisterSerializer,
    UserRemoveAccountConfirmSerializer,
    UserRestoreAccountSerializer,
    UserSendEmailRestoreAccountSerializer,
)
from api.v1.account.serializers.serializer import (
    UserFollowingsCreateSerializer,
    UserFollowingsRetrieveSerializer,
    UserLikedTrackCreateSerializer,
    UserPlaylistByIDRetrieveSerializer,
    UserPlaylistByIDUpdateSerializer,
    UserPlaylistCollaboratorCreateSerializer,
    UserPlaylistCreateSerializer,
    UserPlaylistFolderByIDRetrieveSerializer,
    UserPlaylistFolderByIDUpdateSerializer,
    UserPlaylistFolderCreateSerializer,
    UserPlaylistFolderRetrieveSerializer,
    UserPlaylistTrackByIDCreateSerializer,
    UserPlaylistsRetrieveSerializer,
    UserRetrieveSerializer,
    UserUpdateSerializer,
)


class SchemaResponseSerializer(serializers.Serializer):
    detail = serializers.CharField()
    code = serializers.CharField()

class TokenObtainPairResponseSerializer(serializers.Serializer):
    access = serializers.CharField()
    refresh = serializers.CharField()

class TokenRefreshResponseSerializer(serializers.Serializer):
    access = serializers.CharField()

class UserResponseSerializer(serializers.Serializer):
    first_name = serializers.CharField()
    last_name = serializers.CharField()
    username = serializers.CharField()
    email = serializers.EmailField()
    premium = serializers.BooleanField()
    language = CountryField()

class PasswordResetResponse(serializers.Serializer):
    status = serializers.CharField()


class PasswordResetErrorResponse(serializers.Serializer):
    detail = serializers.CharField()


class UserUpdateResponseSerializer(serializers.Serializer):
    first_name = serializers.CharField()
    last_name = serializers.CharField()
    username = serializers.CharField()
    email = serializers.EmailField()
    language = CountryField()
    avatar = serializers.ImageField()

def authentication_error(description, example_name, detail, code):
    return OpenApiResponse(
        response=SchemaResponseSerializer,
        description=_(description),
        examples=[
            OpenApiExample(
                name=example_name,
                value={'detail': detail, 'code': code},
                response_only=True,
            )
        ],
    )


def validation_error(description, example_name, detail, code):
    return OpenApiResponse(
        response=SchemaResponseSerializer,
        description=_(description),
        examples=[
            OpenApiExample(
                name=example_name,
                value={'detail': detail, 'code': code},
                response_only=True,
            )
        ],
    )


def not_found_error(description, example_name, detail, code):
    return OpenApiResponse(
        response=SchemaResponseSerializer,
        description=_(description),
        examples=[
            OpenApiExample(
                name=example_name,
                value={'detail': detail, 'code': code},
                response_only=True,
            )
        ],
    )

FOLDER_ID_PARAMETER = OpenApiParameter(
    name='folder_id',
    type=OpenApiTypes.UUID,
    location=OpenApiParameter.PATH,
    required=True,
    description='UUID of the playlist folder.',
)

PLAYLIST_ID_PARAMETER = OpenApiParameter(
    name='playlist_id',
    type=OpenApiTypes.UUID,
    location=OpenApiParameter.PATH,
    required=True,
    description='UUID of the playlist.',
)

ARTIST_ID_PARAMETER = OpenApiParameter(
    name='artist_id',
    type=OpenApiTypes.UUID,
    location=OpenApiParameter.PATH,
    required=True,
    description='UUID of the artist.',
)

TRACK_ID_PARAMETER = OpenApiParameter(
    name='track_id',
    type=OpenApiTypes.UUID,
    location=OpenApiParameter.PATH,
    required=True,
    description='UUID of the track.',
)

SUBFOLDER_ID_PARAMETER = OpenApiParameter(
    name='subfolder_id',
    type=OpenApiTypes.UUID,
    location=OpenApiParameter.PATH,
    required=True,
    description='UUID of the subfolder.',
)


LOGIN_SCHEMA = extend_schema(
    tags=['User Authentication'],
    operation_id='loginUser',
    summary=_('Log in to an account'),
    description=_(
        'Authenticates an account and validates the device and fingerprint associated '
        'with the request, On success, access and refresh credentials are returned '
        'and authentication cookies are set'
    ),
    request=CustomTokenObtainPairSerializer,
    responses={
        200: OpenApiResponse(
            response=TokenObtainPairResponseSerializer,
            description=_('Login successful'),
            examples=[
                OpenApiExample(
                    name='Login successful',
                    value={'access': 'access_token', 'refresh': 'refresh_token'},
                    response_only=True,
                )
            ],
        ),
        401: OpenApiResponse(
            response=SchemaResponseSerializer,
            description=_('Login failed'),
            examples=[
                OpenApiExample(
                    name='Inactive account',
                    value={'detail': 'Login failed', 'code': 'no_active_account'},
                    response_only=True,
                ),
                OpenApiExample(
                    name='Invalid credentials',
                    value={'detail': 'Login failed', 'code': 'login_failed'},
                    response_only=True,
                ),
            ],
        ),
    },
)

TOKEN_REFRESH = extend_schema(
    tags=['User Authentication'],
    operation_id='refreshUserAccessToken',
    summary=_('Refresh an access token'),
    description=_(
        'Validates the refresh token and current device fingerprint, then issues '
        'a new access token. Refresh-token rotation is applied when enabled.'
    ),
    request=CustomTokenRefreshSerializer,
    responses={
        200: OpenApiResponse(
            response=TokenRefreshResponseSerializer,
            description=_('Access token refreshed successfully'),
            examples=[
                OpenApiExample(
                    name='Refreshed access token',
                    value={'access': 'access_token'},
                    response_only=True,
                )
            ],
        ),
        401: OpenApiResponse(
            response=SchemaResponseSerializer,
            description=_('Refresh token or device fingerprint is invalid'),
            examples=[
                OpenApiExample(
                    name='Invalid refresh token',
                    value={'detail': 'Token is invalid or expired', 'code': 'token_not_valid'},
                    response_only=True,
                )
            ],
        ),
    },
)

USER_REGISTER = extend_schema(
    tags=['User Authentication'],
    operation_id='registerUser',
    summary=_('Create a user account'),
    description=_(
        'Creates an inactive account from the supplied registration data, validates '
        'reserved names and password confirmation, and starts email activation'
    ),
    request=UserRegisterSerializer,
    responses={
        201: OpenApiResponse(description=_('Account created successfully')),
        400: validation_error(
            description='Reserved name, duplicate value, or password mismatch',
            example_name='Registration data rejected',
            detail='Invalid registration data',
            code='invalid',
        ),
        500: OpenApiResponse(
            response=SchemaResponseSerializer,
            description=_('Account registration failed'),
            examples=[
                OpenApiExample(
                    name='Registration failure',
                    value={'detail': 'Registration failed', 'code': 'registration_failed'},
                    response_only=True,
                )
            ],
        ),
    },
)

USER_ACTIVATION = extend_schema(
    tags=['User Authentication'],
    operation_id='activateUserAccount',
    summary=_('Activate a user account'),
    description=_(
        'Activates an account using the UID and token delivered by the activation '
        'email, Expired or invalid activation links are rejected'
    ),
    request=UserActivationAccountConfirmSerializer,
    responses={
        200: OpenApiResponse(description=_('Account activated successfully')),
        400: validation_error(
            description='Activation UID or token is invalid or expired',
            example_name='Activation link rejected',
            detail='Invalid link or expiration time has passed',
            code='invalid_link',
        ),
    },
)

USER_ACTIVATE_ACCOUNT = extend_schema(
    tags=['User Authentication'],
    operation_id='requestAccountActivation',
    summary=_('Request account activation'),
    description=_(
        'Sends an activation email to the account associated with the supplied '
        'email address. The account remains inactive until the activation link '
        'is confirmed'
    ),
    request=UserActivateAccountSerializer,
    responses={
        200: OpenApiResponse(description=_('Activation email sent')),
        404: not_found_error(
            'The account was not found',
            'Account not found',
            'No account exists for the supplied email address',
            'not_found',
        ),
    },
)

USER_VIEW = extend_schema_view(
    get=extend_schema(
        tags=['User Information'],
        operation_id='retrieveCurrentUser',
        summary=_('Retrieve the authenticated user'),
        description=_(
            'Returns profile fields for the currently authenticated account. '
            'Authentication credentials must pass custom JWT and fingerprint validation.'
        ),
        responses={
            200: OpenApiResponse(response=UserRetrieveSerializer, description=_('Profile returned successfully')),
            401: authentication_error(
                description='Authentication is required',
                example_name='Profile retrieval requires authentication',
                detail='Authentication credentials were not provided.',
                code='not_authenticated',
            ),
        },
    ),
    put=extend_schema(
        tags=['User Information'],
        operation_id='replaceCurrentUser',
        summary=_('Update the authenticated user profile'),
        description=_(
            'Updates fields supplied for the authenticated account. The implementation '
            'uses partial-update semantics for PUT, so omitted fields remain unchanged.'
        ),
        request=UserUpdateSerializer,
        responses={
            200: OpenApiResponse(response=UserUpdateResponseSerializer, description=_('Profile updated successfully')),
            400: validation_error(
                description='Invalid or duplicate profile data',
                example_name='Profile update rejected',
                detail='Invalid profile data',
                code='invalid',
            ),
            401: authentication_error(
                'Authentication is required',
                'Profile update requires authentication',
                'Authentication credentials were not provided.',
                'not_authenticated',
            ),
        },
    ),
    patch=extend_schema(
        tags=['User Information'],
        operation_id='updateCurrentUser',
        summary=_('Partially update the authenticated user profile'),
        description=_(
            'Updates only fields supplied in the request. Submitted email addresses '
            'are validated for uniqueness while excluding the current user.'
        ),
        request=UserUpdateSerializer,
        responses={
            200: OpenApiResponse(response=UserUpdateResponseSerializer, description=_('Profile updated successfully')),
            400: validation_error(
                'Invalid or duplicate profile data',
                'Profile patch rejected',
                'Invalid profile data',
                'invalid',
            ),
            401: authentication_error(
                'Authentication is required',
                'Profile patch requires authentication',
                'Authentication credentials were not provided.',
                'not_authenticated',
            ),
        },
    ),
)

USER_LOGOUT = extend_schema(
    tags=['User Authentication'],
    operation_id='logoutUser',
    summary=_('Logout of the account'),
    description=_(
        'Invalidates outstanding refresh tokens for the authenticated account and '
        'removes the active device and fingerprint session'
    ),
    responses={
        204: OpenApiResponse(description=_('Account logged out successfully')),
        401: authentication_error(
            description='Authentication is required',
            example_name='Logout requires authentication',
            detail='Authentication credentials were not provided.',
            code='not_authenticated',
        ),
        500: OpenApiResponse(
            response=SchemaResponseSerializer,
            description=_('Logout failed'),
            examples=[
                OpenApiExample(
                    name='Logout failure',
                    value={'detail': 'Logout unsuccessful', 'code': 'logout_unsuccessful'},
                    response_only=True,
                )
            ],
        ),
    },
)

USER_CHANGE_PASSWORD = extend_schema(
    tags=['User Authentication'],
    operation_id='changeCurrentUserPassword',
    summary=_('Change the current user password'),
    description=_(
        'Validates the old password and sets a new password for the authenticated '
        'account, Device fingerprint information is used for failure tracking'
    ),
    request=UserChangePasswordSerializer,
    responses={
        200: OpenApiResponse(description=_('Password changed successfully')),
        400: validation_error(
            description='The old password is incorrect or the request is invalid',
            example_name='Password change rejected',
            detail='The old password does not match the registered password',
            code='do_not_match_old_password'
        ),
        401: authentication_error(
            'Authentication is required',
            'Password change requires authentication',
            'Authentication credentials were not provided.',
            'not_authenticated',
        ),
    },
)

USER_RESET_PASSWORD_VALIDATE_TOKEN = extend_schema(
    tags=['User Authentication'],
    operation_id='validatePasswordResetToken',
    summary=_('Validate a password reset token'),
    description=_('Checks whether the password-reset token can be used before confirmation'),
    responses={
        200: OpenApiResponse(response=PasswordResetResponse, description=_('Password reset token is valid')),
        404: OpenApiResponse(response=PasswordResetErrorResponse, description=_('Password reset token is invalid')),
    },
)

USER_RESET_PASSWORD_CONFIRM = extend_schema(
    tags=['User Authentication'],
    operation_id='confirmPasswordReset',
    summary=_('Confirm a password reset'),
    description=_('Uses the reset credentials supplied by the password-reset flow to set a new password'),
    responses={
        200: OpenApiResponse(response=PasswordResetResponse, description=_('Password reset successfully')),
        404: OpenApiResponse(response=PasswordResetErrorResponse, description=_('Password reset failed')),
    },
)

USER_RESET_PASSWORD_REQUEST_TOKEN = extend_schema(
    tags=['User Authentication'],
    operation_id='requestPasswordReset',
    summary=_('Request a password reset'),
    description=_('Creates a password-reset token and sends reset instructions through the configured service'),
    responses={
        200: OpenApiResponse(response=PasswordResetResponse, description=_('Password reset request submitted')),
    },
)

USER_SEND_EMAIL_RESTORE_ACCOUNT = extend_schema(
    tags=['User Authentication'],
    operation_id='sendAccountRestoreEmail',
    summary=_('Send an account restoration email'),
    description=_('Looks up an archived account by email and sends an account-restoration verification link.'),
    request=UserSendEmailRestoreAccountSerializer,
    responses={
        200: OpenApiResponse(description=_('Restoration email sent')),
        404: not_found_error(
            'The archived account was not found',
            'Archived account not found',
            'User not found in the archive data',
            'not_found',
        ),
    },
)

USER_RESTORE_ACCOUNT = extend_schema(
    tags=['User Authentication'],
    operation_id='restoreUserAccount',
    summary=_('Restore a deleted account'),
    description=_('Validates the UID and token from the restoration link and restores the represented account.'),
    request=UserRestoreAccountSerializer,
    responses={
        200: OpenApiResponse(description=_('Account restored successfully')),
        400: validation_error(
            'The restoration link is invalid or has expired',
            'Restoration link rejected',
            'Invalid link or expiration time has passed',
            'invalid_link',
        ),
    },
)

USER_REMOVE_ACCOUNT = extend_schema(
    tags=['User Authentication'],
    operation_id='requestCurrentUserRemoval',
    summary=_('Request account deletion'),
    description=_(
        'Sends an account-deletion confirmation link to the authenticated user. '
        'The account is not deleted until confirmation is completed.'
    ),
    responses={
        200: OpenApiResponse(description=_('Account-removal email sent')),
        401: authentication_error(
            'Authentication is required',
            'Account removal request requires authentication',
            'Authentication credentials were not provided.',
            'not_authenticated',
        ),
    },
)

USER_REMOVE_ACCOUNT_CONFIRM = extend_schema(
    tags=['User Authentication'],
    operation_id='confirmCurrentUserRemoval',
    summary=_('Confirm account deletion'),
    description=_('Validates the removal UID and token, then applies account deletion.'),
    request=UserRemoveAccountConfirmSerializer,
    responses={
        200: OpenApiResponse(description=_('Account removed successfully')),
        400: validation_error(
            'The removal link is invalid or has expired',
            'Removal link rejected',
            'Invalid link or expiration time has passed',
            'invalid_link',
        ),
    },
)

USER_FOLLOWING = extend_schema_view(
    get=extend_schema(
        tags=['Followed Artists'],
        operation_id='listCurrentUserFollowings',
        summary=_('List followed artists'),
        description=_('Returns the artists followed by the authenticated user.'),
        responses={
            200: OpenApiResponse(response=UserFollowingsRetrieveSerializer(many=True), description=_('Followed artists')),
            401: authentication_error(
                'Authentication is required',
                'Listing followed artists requires authentication',
                'Authentication credentials were not provided.',
                'not_authenticated',
            ),
        },
    ),
    post=extend_schema(
        tags=['Followed Artists'],
        operation_id='followArtist',
        summary=_('Follow an artist'),
        description=_('Creates a follow relationship between the authenticated user and the specified artist.'),
        request=UserFollowingsCreateSerializer,
        responses={
            201: OpenApiResponse(response=UserFollowingsRetrieveSerializer, description=_('Artist followed successfully')),
            400: validation_error(
                'The artist UUID is invalid',
                'Artist follow request rejected',
                'Invalid artist ID',
                'invalid',
            ),
            404: not_found_error(
                'Artist was not found',
                'Artist does not exist',
                'Artist not found',
                'not_found',
            ),
            401: authentication_error(
                'Authentication is required',
                'Following artists requires authentication',
                'Authentication credentials were not provided.',
                'not_authenticated',
            ),
        },
    ),
)

USER_FOLLOWING_BY_ID = extend_schema(
    tags=['Followed Artists'],
    operation_id='unfollowArtist',
    summary=_('Unfollow an artist'),
    description=_('Deletes the authenticated user follow relationship for the specified artist.'),
    parameters=[ARTIST_ID_PARAMETER],
    responses={
        200: OpenApiResponse(description=_('Artist unfollowed successfully')),
        404: not_found_error(
            'Follow relationship was not found',
            'Artist is not followed',
            'Artist not found',
            'not_found',
        ),
        401: authentication_error(
            'Authentication is required',
            'Unfollowing an artist requires authentication',
            'Authentication credentials were not provided.',
            'not_authenticated',
        ),
    },
)

USER_PLAYLIST = extend_schema_view(
    get=extend_schema(
        tags=['User Playlists'],
        operation_id='listCurrentUserPlaylists',
        summary=_('List owned playlists'),
        description=_('Returns playlists owned by the authenticated user using configured pagination.'),
        responses={
            200: OpenApiResponse(response=UserPlaylistsRetrieveSerializer(many=True), description=_('Owned playlists')),
            401: authentication_error(
                'Authentication is required',
                'Listing playlists requires authentication',
                'Authentication credentials were not provided.',
                'not_authenticated',
            ),
        },
    ),
    post=extend_schema(
        tags=['User Playlists'],
        operation_id='createUserPlaylist',
        summary=_('Create a playlist'),
        description=_('Creates a playlist owned by the authenticated user with a unique name of at most 50 characters.'),
        request=UserPlaylistCreateSerializer,
        responses={
            201: OpenApiResponse(response=UserPlaylistByIDRetrieveSerializer, description=_('Playlist created successfully')),
            400: validation_error(
                'Invalid playlist data or duplicate playlist name',
                'Playlist creation rejected',
                'Invalid playlist data',
                'invalid',
            ),
            401: authentication_error(
                'Authentication is required',
                'Creating a playlist requires authentication',
                'Authentication credentials were not provided.',
                'not_authenticated',
            ),
        },
    ),
)

USER_PLAYLIST_BY_ID = extend_schema_view(
    get=extend_schema(
        tags=['User Playlists'],
        operation_id='retrieveUserPlaylist',
        summary=_('Retrieve a playlist'),
        description=_('Returns the playlist, owner, collaborators, and tracks associated with the UUID.'),
        parameters=[PLAYLIST_ID_PARAMETER],
        responses={
            200: OpenApiResponse(response=UserPlaylistByIDRetrieveSerializer, description=_('Playlist returned successfully')),
            404: not_found_error(
                'Playlist was not found',
                'Playlist does not exist',
                'Playlist not found',
                'not_found',
            ),
            401: authentication_error(
                'Authentication is required',
                'Retrieving a playlist requires authentication',
                'Authentication credentials were not provided.',
                'not_authenticated',
            ),
        },
    ),
    put=extend_schema(
        tags=['User Playlists'],
        operation_id='replaceUserPlaylist',
        summary=_('Update a playlist'),
        description=_('Updates playlist fields supplied in the request using partial update semantics.'),
        parameters=[PLAYLIST_ID_PARAMETER],
        request=UserPlaylistByIDUpdateSerializer,
        responses={
            200: OpenApiResponse(response=UserPlaylistByIDUpdateSerializer, description=_('Playlist updated successfully')),
            400: validation_error(
                'Invalid playlist data',
                'Playlist update rejected',
                'Invalid playlist data',
                'invalid',
            ),
            404: not_found_error(
                'Playlist was not found',
                'Playlist does not exist',
                'Playlist not found',
                'not_found',
            ),
            401: authentication_error(
                'Authentication is required',
                'Updating a playlist requires authentication',
                'Authentication credentials were not provided.',
                'not_authenticated',
            ),
        },
    ),
    patch=extend_schema(
        tags=['User Playlists'],
        operation_id='updateUserPlaylist',
        summary=_('Partially update a playlist'),
        description=_('Updates only playlist fields included in the request.'),
        parameters=[PLAYLIST_ID_PARAMETER],
        request=UserPlaylistByIDUpdateSerializer,
        responses={
            200: OpenApiResponse(response=UserPlaylistByIDUpdateSerializer, description=_('Playlist updated successfully')),
            400: validation_error(
                'Invalid playlist data',
                'Playlist patch rejected',
                'Invalid playlist data',
                'invalid',
            ),
            404: not_found_error(
                'Playlist was not found',
                'Playlist does not exist',
                'Playlist not found',
                'not_found',
            ),
            401: authentication_error(
                'Authentication is required',
                'Updating a playlist requires authentication',
                'Authentication credentials were not provided.',
                'not_authenticated',
            ),
        },
    ),
    delete=extend_schema(
        tags=['User Playlists'],
        operation_id='deleteUserPlaylist',
        summary=_('Delete a playlist'),
        description=_('Deletes the playlist identified by the supplied UUID.'),
        parameters=[PLAYLIST_ID_PARAMETER],
        responses={
            204: OpenApiResponse(description=_('Playlist deleted successfully')),
            404: not_found_error(
                'Playlist was not found',
                'Playlist does not exist',
                'Playlist not found',
                'not_found',
            ),
            401: authentication_error(
                'Authentication is required',
                'Deleting a playlist requires authentication',
                'Authentication credentials were not provided.',
                'not_authenticated',
            ),
        },
    ),
)

USER_PLAYLIST_COLLABORATOR_BY_ID = extend_schema(
    tags=['User Playlists'],
    operation_id='addUserPlaylistCollaborator',
    summary=_('Add a playlist collaborator'),
    description=_('Adds an existing user as a collaborator; the authenticated user must own the playlist.'),
    parameters=[PLAYLIST_ID_PARAMETER],
    request=UserPlaylistCollaboratorCreateSerializer,
    responses={
        201: OpenApiResponse(description=_('Collaborator added successfully')),
        400: validation_error(
            'The collaborator user UUID is invalid',
            'Collaborator request rejected',
            'Invalid collaborator user ID',
            'invalid',
        ),
        401: authentication_error(
            'Authentication is required',
            'Adding a collaborator requires authentication',
            'Authentication credentials were not provided.',
            'not_authenticated',
        ),
        403: OpenApiResponse(response=SchemaResponseSerializer, description=_('The authenticated user does not own the playlist')),
        404: not_found_error(
            'Playlist was not found',
            'Playlist does not exist',
            'Playlist not found',
            'not_found',
        ),
    },
)

USER_PLAYLIST_FOLDER = extend_schema_view(
    get=extend_schema(
        tags=['User Playlist Folders'],
        operation_id='listUserPlaylistFolders',
        summary=_('List top-level playlist folders'),
        description=_('Returns owned playlist folders that have no parent folder.'),
        responses={
            200: OpenApiResponse(response=UserPlaylistFolderRetrieveSerializer(many=True), description=_('Top-level folders')),
            401: authentication_error(
                'Authentication is required',
                'Listing playlist folders requires authentication',
                'Authentication credentials were not provided.',
                'not_authenticated',
            ),
        },
    ),
    post=extend_schema(
        tags=['User Playlist Folders'],
        operation_id='createUserPlaylistFolder',
        summary=_('Create a playlist folder'),
        description=_('Creates an owned folder; an optional parent ID may place it beneath an existing folder.'),
        request=UserPlaylistFolderCreateSerializer,
        responses={
            201: OpenApiResponse(response=UserPlaylistFolderByIDRetrieveSerializer, description=_('Folder created successfully')),
            400: validation_error(
                'Invalid folder data or parent ID',
                'Folder creation rejected',
                'Invalid folder data',
                'invalid',
            ),
            404: not_found_error(
                'Parent folder was not found',
                'Parent folder does not exist',
                'Parent playlist folder not found',
                'not_found',
            ),
            401: authentication_error(
                'Authentication is required',
                'Creating a playlist folder requires authentication',
                'Authentication credentials were not provided.',
                'not_authenticated',
            ),
        },
    ),
)

USER_PLAYLIST_FOLDER_BY_ID = extend_schema_view(
    get=extend_schema(
        tags=['User Playlist Folders'],
        operation_id='retrieveUserPlaylistFolder',
        summary=_('Retrieve a playlist folder'),
        description=_('Returns an owned folder with its playlists and subfolders.'),
        parameters=[FOLDER_ID_PARAMETER],
        responses={
            200: OpenApiResponse(response=UserPlaylistFolderByIDRetrieveSerializer, description=_('Folder returned successfully')),
            404: not_found_error(
                'Folder was not found',
                'Playlist folder does not exist',
                'Playlist folder not found',
                'not_found',
            ),
            401: authentication_error(
                'Authentication is required',
                'Retrieving a playlist folder requires authentication',
                'Authentication credentials were not provided.',
                'not_authenticated',
            ),
        },
    ),
    put=extend_schema(
        tags=['User Playlist Folders'],
        operation_id='replaceUserPlaylistFolder',
        summary=_('Update a playlist folder'),
        description=_('Updates fields supplied for an owned folder using partial update semantics.'),
        parameters=[FOLDER_ID_PARAMETER],
        request=UserPlaylistFolderByIDUpdateSerializer,
        responses={
            200: OpenApiResponse(response=UserPlaylistFolderByIDUpdateSerializer, description=_('Folder updated successfully')),
            400: validation_error(
                'Invalid folder data',
                'Folder update rejected',
                'Invalid folder data',
                'invalid',
            ),
            404: not_found_error(
                'Folder was not found',
                'Playlist folder does not exist',
                'Playlist folder not found',
                'not_found',
            ),
            401: authentication_error(
                'Authentication is required',
                'Updating a playlist folder requires authentication',
                'Authentication credentials were not provided.',
                'not_authenticated',
            ),
        },
    ),
    patch=extend_schema(
        tags=['User Playlist Folders'],
        operation_id='updateUserPlaylistFolder',
        summary=_('Partially update a playlist folder'),
        description=_('Updates only fields supplied for the owned playlist folder.'),
        parameters=[FOLDER_ID_PARAMETER],
        request=UserPlaylistFolderByIDUpdateSerializer,
        responses={
            200: OpenApiResponse(response=UserPlaylistFolderByIDUpdateSerializer, description=_('Folder updated successfully')),
            400: validation_error(
                'Invalid folder data',
                'Folder patch rejected',
                'Invalid folder data',
                'invalid',
            ),
            404: not_found_error(
                'Folder was not found',
                'Playlist folder does not exist',
                'Playlist folder not found',
                'not_found',
            ),
            401: authentication_error(
                'Authentication is required',
                'Updating a playlist folder requires authentication',
                'Authentication credentials were not provided.',
                'not_authenticated',
            ),
        },
    ),
    delete=extend_schema(
        tags=['User Playlist Folders'],
        operation_id='deleteUserPlaylistFolder',
        summary=_('Delete a playlist folder'),
        description=_('Deletes the owned folder identified by the UUID path parameter.'),
        parameters=[FOLDER_ID_PARAMETER],
        responses={
            204: OpenApiResponse(description=_('Folder deleted successfully')),
            404: not_found_error(
                'Folder was not found',
                'Playlist folder does not exist',
                'Playlist folder not found',
                'not_found',
            ),
            401: authentication_error(
                'Authentication is required',
                'Deleting a playlist folder requires authentication',
                'Authentication credentials were not provided.',
                'not_authenticated',
            ),
        },
    ),
)

USER_PLAYLIST_FOLDER_PLAYLIST_BY_ID = extend_schema_view(
    get=extend_schema(
        tags=['User Playlist Folders'],
        operation_id='retrievePlaylistInFolder',
        summary=_('Retrieve a playlist in a folder'),
        description=_('Returns a playlist only when it is contained in the specified owned folder.'),
        parameters=[FOLDER_ID_PARAMETER, PLAYLIST_ID_PARAMETER],
        responses={
            200: OpenApiResponse(response=UserPlaylistByIDRetrieveSerializer, description=_('Playlist returned successfully')),
            404: not_found_error(
                'Folder, playlist, or relationship was not found',
                'Playlist is not in the folder',
                'Playlist not found in folder',
                'not_found',
            ),
            401: authentication_error(
                'Authentication is required',
                'Retrieving a playlist from a folder requires authentication',
                'Authentication credentials were not provided.',
                'not_authenticated',
            ),
        },
    ),
    post=extend_schema(
        tags=['User Playlist Folders'],
        operation_id='addPlaylistToFolder',
        summary=_('Add a playlist to a folder'),
        description=_('Adds an owned playlist to an owned folder without changing the playlist.'),
        parameters=[FOLDER_ID_PARAMETER, PLAYLIST_ID_PARAMETER],
        responses={
            201: OpenApiResponse(response=UserPlaylistByIDRetrieveSerializer, description=_('Playlist added successfully')),
            404: not_found_error(
                'Folder or playlist was not found',
                'Folder or playlist does not exist',
                'Playlist not found',
                'not_found',
            ),
            401: authentication_error(
                'Authentication is required',
                'Adding a playlist to a folder requires authentication',
                'Authentication credentials were not provided.',
                'not_authenticated',
            ),
        },
    ),
    delete=extend_schema(
        tags=['User Playlist Folders'],
        operation_id='removePlaylistFromFolder',
        summary=_('Remove a playlist from a folder'),
        description=_('Removes the relationship while preserving the playlist and folder.'),
        parameters=[FOLDER_ID_PARAMETER, PLAYLIST_ID_PARAMETER],
        responses={
            204: OpenApiResponse(description=_('Playlist removed successfully')),
            404: not_found_error(
                'Folder or playlist was not found',
                'Folder or playlist does not exist',
                'Playlist not found',
                'not_found',
            ),
            401: authentication_error(
                'Authentication is required',
                'Removing a playlist from a folder requires authentication',
                'Authentication credentials were not provided.',
                'not_authenticated',
            ),
        },
    ),
)

USER_PLAYLIST_FOLDER_SUBFOLDERS = extend_schema_view(
    get=extend_schema(
        tags=['User Playlist Folders'],
        operation_id='listPlaylistSubfolders',
        summary=_('List playlist subfolders'),
        description=_('Returns direct subfolders beneath the specified owned parent folder.'),
        parameters=[FOLDER_ID_PARAMETER],
        responses={
            200: OpenApiResponse(response=UserPlaylistFolderRetrieveSerializer(many=True), description=_('Subfolders')),
            401: authentication_error(
                'Authentication is required',
                'Listing playlist subfolders requires authentication',
                'Authentication credentials were not provided.',
                'not_authenticated',
            ),
        },
    ),
    post=extend_schema(
        tags=['User Playlist Folders'],
        operation_id='createPlaylistSubfolder',
        summary=_('Create a playlist subfolder'),
        description=_('Creates a child folder beneath the specified owned parent folder.'),
        parameters=[FOLDER_ID_PARAMETER],
        request=UserPlaylistFolderCreateSerializer,
        responses={
            201: OpenApiResponse(response=UserPlaylistFolderByIDRetrieveSerializer, description=_('Subfolder created successfully')),
            400: validation_error(
                'Invalid subfolder data',
                'Subfolder creation rejected',
                'Invalid folder data',
                'invalid',
            ),
            404: not_found_error(
                'Parent folder was not found',
                'Parent folder does not exist',
                'Parent playlist folder not found',
                'not_found',
            ),
            401: authentication_error(
                'Authentication is required',
                'Creating a playlist subfolder requires authentication',
                'Authentication credentials were not provided.',
                'not_authenticated',
            ),
        },
    ),
)

USER_PLAYLIST_FOLDER_SUBFOLDER_BY_ID = extend_schema(
    tags=['User Playlist Folders'],
    operation_id='deletePlaylistSubfolder',
    summary=_('Delete a playlist subfolder'),
    description=_('Deletes a subfolder only when it belongs directly to the specified owned parent folder.'),
    parameters=[FOLDER_ID_PARAMETER, SUBFOLDER_ID_PARAMETER],
    responses={
        204: OpenApiResponse(description=_('Subfolder deleted successfully')),
        404: not_found_error(
            'Subfolder or parent relationship was not found',
            'Subfolder is not a child of the parent',
            'Subfolder not found',
            'not_found',
        ),
        401: authentication_error(
            'Authentication is required',
            'Deleting a playlist subfolder requires authentication',
            'Authentication credentials were not provided.',
            'not_authenticated',
        ),
    },
)

USER_PLAYLIST_TRACK_BY_ID = extend_schema(
    tags=['User Playlists'],
    operation_id='removeTrackFromPlaylist',
    summary=_('Remove a track from a playlist'),
    description=_('Removes the track relationship from the playlist without deleting the track.'),
    parameters=[PLAYLIST_ID_PARAMETER, TRACK_ID_PARAMETER],
    responses={
        204: OpenApiResponse(description=_('Track removed successfully')),
        404: not_found_error(
            'Playlist or track was not found',
            'Playlist or track does not exist',
            'Playlist or track not found',
            'not_found',
        ),
        401: authentication_error(
            'Authentication is required',
            'Removing a playlist track requires authentication',
            'Authentication credentials were not provided.',
            'not_authenticated',
        ),
    },
)

USER_PLAYLIST_TRACK = extend_schema(
    tags=['User Playlists'],
    operation_id='addTrackToPlaylist',
    summary=_('Add a track to a playlist'),
    description=_('Adds the track identified in the request body to the specified playlist.'),
    parameters=[PLAYLIST_ID_PARAMETER],
    request=UserPlaylistTrackByIDCreateSerializer,
    responses={
        201: OpenApiResponse(description=_('Track added successfully')),
        400: validation_error(
            'The track UUID is invalid',
            'Track addition rejected',
            'Invalid track ID',
            'invalid',
        ),
        404: not_found_error(
            'Playlist or track was not found',
            'Playlist or track does not exist',
            'Playlist not found',
            'not_found',
        ),
        401: authentication_error(
            'Authentication is required',
            'Adding a track to a playlist requires authentication',
            'Authentication credentials were not provided.',
            'not_authenticated',
        ),
    },
)

USER_LIKED_TRACK = extend_schema_view(
    get=extend_schema(
        tags=['User Liked Tracks'],
        operation_id='listLikedTracks',
        summary=_('List liked tracks'),
        description=_('Returns tracks liked by the authenticated user.'),
        responses={
            200: OpenApiResponse(description=_('Liked tracks')),
            401: authentication_error(
                'Authentication is required',
                'Listing liked tracks requires authentication',
                'Authentication credentials were not provided.',
                'not_authenticated',
            ),
        },
    ),
    post=extend_schema(
        tags=['User Liked Tracks'],
        operation_id='likeTrack',
        summary=_('Like a track'),
        description=_('Creates a liked-track relationship for the authenticated user and supplied track UUID.'),
        request=UserLikedTrackCreateSerializer,
        responses={
            201: OpenApiResponse(description=_('Track liked successfully')),
            400: validation_error(
                'The track UUID is invalid',
                'Track like rejected',
                'Invalid track ID',
                'invalid',
            ),
            401: authentication_error(
                'Authentication is required',
                'Liking a track requires authentication',
                'Authentication credentials were not provided.',
                'not_authenticated',
            ),
        },
    ),
)

USER_LIKED_TRACK_BY_ID = extend_schema(
    tags=['User Liked Tracks'],
    operation_id='unlikeTrack',
    summary=_('Unlike a track'),
    description=_('Removes the liked-track relationship for the authenticated user and specified track.'),
    parameters=[TRACK_ID_PARAMETER],
    responses={
        204: OpenApiResponse(description=_('Track unliked successfully')),
        404: not_found_error(
            'Liked track was not found',
            'Track is not in the liked collection',
            'Liked track not found',
            'not_found',
        ),
        401: authentication_error(
            'Authentication is required',
            'Unliking a track requires authentication',
            'Authentication credentials were not provided.',
            'not_authenticated',
        ),
    },
)
