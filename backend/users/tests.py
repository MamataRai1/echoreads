from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase
from django.contrib.auth import get_user_model
from unittest.mock import patch

User = get_user_model()

class AuthAPITests(APITestCase):
    def setUp(self):
        self.register_url = reverse('auth_register')
        self.login_url = reverse('token_obtain_pair')
        self.profile_url = reverse('user_profile')
        
        self.user_data = {
            'username': 'testuser',
            'email': 'testuser@example.com',
            'password': 'StrongPassword123!'
        }
        
    def test_user_registration_success(self):
        """
        Ensure we can register a new user and receive JWT tokens.
        """
        response = self.client.post(self.register_url, self.user_data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertIn('access', response.data)
        self.assertIn('refresh', response.data)
        self.assertEqual(response.data['user']['username'], self.user_data['username'])
        self.assertEqual(response.data['user']['email'], self.user_data['email'])
        
    def test_user_registration_duplicate_email(self):
        """
        Ensure we cannot register two users with the same email.
        """
        # Register first user
        self.client.post(self.register_url, self.user_data, format='json')
        
        # Try registering second user with same email but different username
        duplicate_data = {
            'username': 'testuser2',
            'email': 'testuser@example.com',
            'password': 'AnotherPassword123!'
        }
        response = self.client.post(self.register_url, duplicate_data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('email', response.data)

    def test_user_login_success(self):
        """
        Ensure we can login and receive JWT tokens.
        """
        # First register user
        User.objects.create_user(
            username=self.user_data['username'],
            email=self.user_data['email'],
            password=self.user_data['password']
        )
        
        # Try logging in
        login_data = {
            'username': self.user_data['username'],
            'password': self.user_data['password']
        }
        response = self.client.post(self.login_url, login_data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn('access', response.data)
        self.assertIn('refresh', response.data)

    def test_user_profile_without_token(self):
        """
        Ensure profile access is denied if no JWT token is supplied.
        """
        response = self.client.get(self.profile_url)
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_user_profile_with_token(self):
        """
        Ensure profile access is allowed and details are correct when JWT token is supplied.
        """
        user = User.objects.create_user(
            username=self.user_data['username'],
            email=self.user_data['email'],
            password=self.user_data['password']
        )
        
        # Login to get token
        login_data = {
            'username': self.user_data['username'],
            'password': self.user_data['password']
        }
        login_response = self.client.post(self.login_url, login_data, format='json')
        token = login_response.data['access']
        
        # Add authorization header
        self.client.credentials(HTTP_AUTHORIZATION='Bearer ' + token)
        
        # Access profile
        response = self.client.get(self.profile_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['username'], self.user_data['username'])
        self.assertEqual(response.data['email'], self.user_data['email'])

    @patch('users.views.send_otp_email')
    @patch('users.views.send_otp_sms')
    def test_request_password_reset_email_channel(self, mock_send_sms, mock_send_email):
        """
        Ensure requesting reset using email sends OTP via email.
        """
        mock_send_email.return_value = True
        User.objects.create_user(
            username='reset_user',
            email='reset@example.com',
            phone_number='9876543210',
            password='Password123!'
        )
        url = reverse('forgot-password-request')
        response = self.client.post(url, {'identity': 'reset@example.com'}, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn("sent to your email address", response.data['message'])
        mock_send_email.assert_called_once()
        mock_send_sms.assert_not_called()

    @patch('users.views.send_otp_email')
    @patch('users.views.send_otp_sms')
    def test_request_password_reset_sms_channel(self, mock_send_sms, mock_send_email):
        """
        Ensure requesting reset using phone number sends OTP via SMS.
        """
        mock_send_sms.return_value = True
        User.objects.create_user(
            username='reset_user2',
            email='reset2@example.com',
            phone_number='9876543212',
            password='Password123!'
        )
        url = reverse('forgot-password-request')
        response = self.client.post(url, {'identity': '9876543212'}, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn("sent to your mobile number", response.data['message'])
        mock_send_sms.assert_called_once()
        mock_send_email.assert_not_called()
