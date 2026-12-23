from django.contrib.auth.models import UserManager
from django.db import models

from api.v1.core.querysets import CustomQuerySet


class UserActiveManager(
    UserManager, 
    models.Manager.from_queryset(CustomQuerySet)
):
    def get_queryset(self):
        return super().get_queryset().filter(
            deleted=False
        )