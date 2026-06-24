# books/views.py
from rest_framework import generics, permissions
from rest_framework.parsers import FormParser, MultiPartParser
from .models import Book
from .serializers import BookSerializer

class BookListCreateView(generics.ListCreateAPIView):
    """
    Handles GET /api/books/ (List user's books)
    Handles POST /api/books/ (Upload a new book)
    """
    serializer_class = BookSerializer
    permission_classes = [permissions.IsAuthenticated]
    parser_classes = [MultiPartParser, FormParser] # Handles file/image uploads

    def get_queryset(self):
        # Filter so users only see their own uploaded books
        return Book.objects.filter(user=self.request.user).order_by('-created_at')

    def perform_create(self, serializer):
        # Automatically tie the uploaded book to the authenticated user
        serializer.save(user=self.request.user)


class BookDetailView(generics.RetrieveUpdateDestroyAPIView):
    """
    Handles GET /api/books/<id>/ (View book details)
    Handles PUT/PATCH /api/books/<id>/ (Update book details)
    Handles DELETE /api/books/<id>/ (Delete a book)
    """
    serializer_class = BookSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        # Ensure users can only modify/view their own books
        return Book.objects.filter(user=self.request.user)
