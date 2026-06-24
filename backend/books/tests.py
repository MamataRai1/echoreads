from django.urls import reverse
# pyrefly: ignore [missing-import]
from rest_framework import status
# pyrefly: ignore [missing-import]
from rest_framework.test import APITestCase
from django.contrib.auth import get_user_model
from django.core.files.uploadedfile import SimpleUploadedFile
from .models import Book

User = get_user_model()

class BookAPITests(APITestCase):
    def setUp(self):
        self.list_create_url = reverse('book-list-create')
        
        # Create two test users
        self.user1 = User.objects.create_user(
            username='user1',
            email='user1@example.com',
            password='Password123!'
        )
        self.user2 = User.objects.create_user(
            username='user2',
            email='user2@example.com',
            password='Password123!'
        )
        
        # Generate login URL and tokens
        self.login_url = reverse('token_obtain_pair')
        
        # Get token for user1
        response = self.client.post(self.login_url, {
            'username': 'user1',
            'password': 'Password123!'
        }, format='json')
        self.token1 = response.data['access']
        
        # Get token for user2
        response = self.client.post(self.login_url, {
            'username': 'user2',
            'password': 'Password123!'
        }, format='json')
        self.token2 = response.data['access']

    def test_list_books_unauthorized(self):
        """
        Ensure unauthenticated requests to list books are blocked.
        """
        response = self.client.get(self.list_create_url)
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_list_books_authorized_empty(self):
        """
        Ensure authenticated requests to list books succeed and return empty initially.
        """
        self.client.credentials(HTTP_AUTHORIZATION='Bearer ' + self.token1)
        response = self.client.get(self.list_create_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 0)

    def test_upload_book_success(self):
        """
        Ensure user can upload a PDF and cover successfully.
        """
        self.client.credentials(HTTP_AUTHORIZATION='Bearer ' + self.token1)
        
        # Mock PDF file and cover image
        pdf_file = SimpleUploadedFile(
            "test_book.pdf",
            b"fake pdf content",
            content_type="application/pdf"
        )
        cover_image = SimpleUploadedFile(
            "test_cover.gif",
            b'\x47\x49\x46\x38\x39\x61\x01\x00\x01\x00\x00\x00\x00\x21\xf9\x04\x01\x00\x00\x00\x00\x2c\x00\x00\x00\x00\x01\x00\x01\x00\x00\x02\x02\x4c\x01\x00\x3b',
            content_type="image/gif"
        )
        
        data = {
            'title': 'Test Book Title',
            'author': 'Test Author',
            'description': 'Test Description',
            'total_pages': 12,
            'pdf_file': pdf_file,
            'cover': cover_image
        }
        
        response = self.client.post(self.list_create_url, data, format='multipart')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['title'], 'Test Book Title')
        self.assertEqual(response.data['author'], 'Test Author')
        self.assertEqual(response.data['total_pages'], 12)
        self.assertIn('pdf_file', response.data)
        self.assertIn('cover', response.data)

        # Cleanup created files in test DB
        for book in Book.objects.all():
            if book.pdf_file:
                book.pdf_file.delete()
            if book.cover:
                book.cover.delete()

    def test_upload_invalid_file_type(self):
        """
        Ensure non-PDF files are blocked from upload.
        """
        self.client.credentials(HTTP_AUTHORIZATION='Bearer ' + self.token1)
        
        # Mock TXT file instead of PDF
        txt_file = SimpleUploadedFile(
            "test_book.txt",
            b"fake txt content",
            content_type="text/plain"
        )
        
        data = {
            'title': 'Test Book Title',
            'author': 'Test Author',
            'pdf_file': txt_file,
        }
        
        response = self.client.post(self.list_create_url, data, format='multipart')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('pdf_file', response.data)

    def test_book_isolation_between_users(self):
        """
        Ensure books belonging to User 1 are not visible or deletable by User 2.
        """
        # Create book for user1
        book1 = Book.objects.create(
            user=self.user1,
            title="User 1 Book",
            author="Author 1",
            total_pages=5,
            pdf_file="books/dummy1.pdf",
            cover="covers/dummy1.jpg"
        )
        
        # Get detail URL for book1
        detail_url = reverse('book-detail', kwargs={'pk': book1.id})
        
        # Attempt to access as User 2 (Should return 404 Not Found since queryset filters by authenticated user)
        self.client.credentials(HTTP_AUTHORIZATION='Bearer ' + self.token2)
        response = self.client.get(detail_url)
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)
        
        # Attempt to delete as User 2
        response = self.client.delete(detail_url)
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)
        
        # Access as User 1 (Should succeed)
        self.client.credentials(HTTP_AUTHORIZATION='Bearer ' + self.token1)
        response = self.client.get(detail_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['title'], "User 1 Book")
        
        # Delete as User 1 (Should succeed)
        response = self.client.delete(detail_url)
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
