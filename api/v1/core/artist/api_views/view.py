from django.utils.translation import gettext_lazy as _
from rest_framework import generics, status

from config.response_handler import APIResponseHandler

from api.v1.core.artist.serializers import RegisterArtistAccountSerializers
from api.v1.core.artist.models import Artist

class RegisterArtistAccountView(generics.CreateAPIView):
    queryset = Artist.objects.all()
    serializer_class = RegisterArtistAccountSerializers

    def post(self, request):
        serializer = RegisterArtistAccountSerializers(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return APIResponseHandler(
            detail=_('Artist account registered successfully'),
            code='artist_account_registered_successfully',
            status=status.HTTP_201_CREATED
        )