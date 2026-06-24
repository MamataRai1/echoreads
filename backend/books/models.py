from django.db import models
from django.conf import settings


class Book(models.Model):

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='books'
    )

    title = models.CharField(
        max_length=255
    )

    author = models.CharField(
        max_length=255
    )

    description = models.TextField(
        blank=True
    )

    cover = models.ImageField(
        upload_to='covers/'
    )

    pdf_file = models.FileField(
        upload_to='books/'
    )

    total_pages = models.IntegerField(
        default=1
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    updated_at = models.DateTimeField(
        auto_now=True
    )

    def __str__(self):
        return self.title