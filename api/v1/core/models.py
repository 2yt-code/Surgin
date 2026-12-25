from django.db import models
from django.utils.translation import gettext_lazy as _
from django.utils import timezone
import uuid

from api.v1.account.managers import UserActiveManager
from api.v1.core.managers import ActiveManager, AllObjectsManager

class BaseModel(models.Model):
    id = models.UUIDField(
        primary_key=True,
        editable=False,
        default=uuid.uuid4,
        db_index=True
    )
    updated = models.DateTimeField(
        _('updated'),
        auto_now=True,
        null=True,
        blank=True
    )
    created = models.DateTimeField(
        _('created'),
        default=timezone.now,
        editable=False
    )
    deleted = models.BooleanField(
        _('deleted'),
        default=False
    )

    objects = ActiveManager()
    all_objects = AllObjectsManager()

    class Meta:
        abstract = True

class UserBaseModel(BaseModel):
    id = models.UUIDField(
        primary_key=True,
        editable=False,
        default=uuid.uuid4,
        db_index=True
    )
    updated = models.DateTimeField(
        _('updated'),
        auto_now=True,
        null=True,
        blank=True
    )
    created = models.DateTimeField(
        _('created'),
        default=timezone.now,
        editable=False
    )
    deleted = models.BooleanField(
        _('deleted'),
        default=False
    )

    objects = UserActiveManager()
    all_objects = AllObjectsManager() # TODO

    class Meta:
        abstract = True