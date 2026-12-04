from django.urls import path

from apps.api.v1.account.api_views import auth as api_auth_views


authentication_urls = [
    path(
        'auth/login/', 
        api_auth_views.CustomTokenObtainPairView.as_view(), 
        name='login-account'
    ),
    path(
        'auth/token-refresh/', 
        api_auth_views.CustomTokenRefreshView.as_view(), 
        name='token-refresh-account'
    ),
    path(
        'auth/register/', 
        api_auth_views.UserRegisterView.as_view(), 
        name='user-register-account'
    ),
    path(
        'auth/logout/', 
        api_auth_views.UserLogoutView.as_view(), 
        name='user-logout-account'
    ),
    path(
        'auth/change-password/',
        api_auth_views.UserChangePasswordView.as_view(),
        name='user-change-password'
    ),
    path(
        'auth/password-reset/', 
        api_auth_views.CustomResetPasswordRequestTokenView.as_view(), 
        name='reset-password-validate'
    ),
    path(
        'auth/password-reset/confirm/', 
        api_auth_views.CustomResetPasswordConfirmView.as_view(), 
        name='reset-password-confirm'
    ),
    path(
        'auth/password-reset/validate-token/', 
        api_auth_views.CustomResetPasswordValidateTokenView.as_view(), 
        name='reset-password-validate'
    ),
    path(
        'auth/activate/',
        api_auth_views.UserActivationAccountView.as_view(),
        name='user-activate-account'
    ),
    path(
        'auth/restore/',
        api_auth_views.UserSendEmailRestoreAccountView.as_view(),
        name='user-send-email-restore-account'
    ),
    path(
        'auth/restore/confirm/',
        api_auth_views.UserRestoreAccountView.as_view(),
        name='user-restore-account'
    )
]
