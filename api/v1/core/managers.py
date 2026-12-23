from django.db import models

from api.v1.core.querysets import CustomQuerySet


class AllObjectsManager(models.Manager.from_queryset(CustomQuerySet)):
    pass


class ActiveManager(AllObjectsManager):
    def get_queryset(self):
        return super().get_queryset().filter(
            deleted=False
        )