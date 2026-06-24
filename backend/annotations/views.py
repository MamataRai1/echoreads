# annotations/views.py
from rest_framework import viewsets, permissions
from .models import Annotation
from .serializers import AnnotationSerializer

class AnnotationViewSet(viewsets.ModelViewSet):
    serializer_class = AnnotationSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        # Always isolate data to the logged-in user
        queryset = Annotation.objects.filter(user=self.request.user)
        
        # Optional filter: /api/annotations/?book=3
        book_id = self.request.query_params.get('book')
        if book_id is not None:
            queryset = queryset.filter(book_id=book_id)
            
        return queryset.order_by('page_number', 'created_at')

    def perform_create(self, serializer):
        # Automatically attach token identity on save
        serializer.save(user=self.request.user)