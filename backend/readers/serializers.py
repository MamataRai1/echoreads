# reader/serializers.py
from rest_framework import serializers
from .models import ReadingProgress

class ReadingProgressSerializer(serializers.ModelSerializer):
    user = serializers.ReadOnlyField(source='user.username')
    book_title = serializers.ReadOnlyField(source='book.title')
    progress_percentage = serializers.SerializerMethodField()

    class Meta:
        model = ReadingProgress
        fields = ['id', 'user', 'book', 'book_title', 'current_page', 'progress_percentage', 'last_read']
        read_only_fields = ['id', 'user', 'last_read']

    def get_progress_percentage(self, obj):
        # Prevent division by zero if total_pages is somehow 0
        if obj.book.total_pages > 0:
            return round((obj.current_page / obj.book.total_pages) * 100, 1)
        return 0.0