# reader/views.py
from rest_framework import viewsets, permissions, status
from rest_framework.decorators import action
from rest_framework.response import Response
from .models import ReadingProgress
from .serializers import ReadingProgressSerializer

class ReadingProgressViewSet(viewsets.ModelViewSet):
    serializer_class = ReadingProgressSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        # A user should only access their own reading progress logs
        return ReadingProgress.objects.filter(user=self.request.user)

    @action(detail=False, methods=['post'], url_path='update')
    def update_progress(self, request):
        """
        Expects payload: {"book": <book_id>, "current_page": <page_number>}
        Upserts the progress state.
        """
        book_id = request.data.get('book')
        current_page = request.data.get('current_page')

        if not book_id or current_page is None:
            return Response(
                {"error": "Both 'book' ID and 'current_page' are required."}, 
                status=status.HTTP_400_BAD_REQUEST
            )

        # Upsert: updates existing log or creates a new entry if first time reading
        progress, created = ReadingProgress.objects.update_or_create(
            user=request.user,
            book_id=book_id,
            defaults={'current_page': current_page}
        )

        serializer = self.get_serializer(progress)
        status_code = status.HTTP_201_CREATED if created else status.HTTP_200_OK
        return Response(serializer.data, status=status_code)