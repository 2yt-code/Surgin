from django.db import models


class CustomQuerySet(models.QuerySet):
    def activate(self):
        return self.update(
            deleted=False,
            is_active=True
        )

    def soft_delete(self):
        return self.update(
            deleted=True
        )

    def restore(self):
        return self.update(
            deleted=False
        )