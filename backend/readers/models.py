from django.db import models
from django.conf import settings
from books.models import Book

class ReadingProgress(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='reading_progresses'
    )
    book = models.ForeignKey(
        Book,
        on_delete=models.CASCADE,
        related_name='progresses'
    )
    current_page = models.IntegerField(
        default=1
    )
    last_read = models.DateTimeField(
        auto_now=True
    )

    class Meta:
        unique_together = ('user', 'book')
        verbose_name_plural = 'Reading Progresses'

    def __str__(self):
        return f"{self.user.username} - {self.book.title} (Page {self.current_page})"
