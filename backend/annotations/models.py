# annotations/models.py
from django.db import models
from django.conf import settings
from books.models import Book

class Annotation(models.Model):
    ANNOTATION_TYPES = [
        ('highlight', 'Highlight'),
        ('note', 'Note'),
        ('emoji', 'Emoji'),
        ('drawing', 'Drawing'),
    ]

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='annotations'
    )
    book = models.ForeignKey(
        Book,
        on_delete=models.CASCADE,
        related_name='annotations'
    )
    page_number = models.IntegerField()
    type = models.CharField(max_length=20, choices=ANNOTATION_TYPES)
    
    # Stores the raw text snippet for highlights/notes, or the emoji character itself
    content = models.TextField(blank=True, null=True)
    
    # Stores viewport bounding boxes, percentages, or canvas paths
    position = models.JSONField(default=dict)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.user.username} - {self.type} on {self.book.title} (Page {self.page_number})"