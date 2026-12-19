from django.db import models


class SoftDeleteQuerySet(models.QuerySet):
    def soft_delete(self):
        return self.update(
            deleted=True
        )

    def restore(self):
        return self.update(
            deleted=False
        )