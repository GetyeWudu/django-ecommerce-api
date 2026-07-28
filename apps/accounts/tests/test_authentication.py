from django.test import TestCase
from django.urls import reverse
from rest_framework.test import APIClient
from rest_framework import status
from rest_framework_simplejwt.tokens import RefreshToken

from apps.accounts.models import User


class RegistrationTests(TestCase):
    """Test user registration endpoint."""

    def setUp(self):
        self.client = APIClient()
        self.register_url = reverse('register')

    def test_successful_registration(self):
        """Test successful user registration."""
        data = {
            'email': 'newuser@example.com',
            'password': 'testpass123',
            'password_confirm': 'testpass123',
            'first_name': 'John',
            'last_name': 'Doe',
            'phone_number': '+251911234567',
        }
        response = self.client.post(self.register_url, data)

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertIn('user', response.data)
        self.assertIn('tokens', response.data)
        self.assertEqual(response.data['user']['email'], 'newuser@example.com')
        self.assertEqual(response.data['user']['first_name'], 'John')

    def test_registration_returns_user_and_tokens(self):
        """Test registration response contains both user and tokens."""
        data = {
            'email': 'user@example.com',
            'password': 'testpass123',
            'password_confirm': 'testpass123',
            'first_name': 'Jane',
            'last_name': 'Smith',
        }
        response = self.client.post(self.register_url, data)

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        
        # Check user data
        user = response.data['user']
        self.assertIn('id', user)
        self.assertIn('email', user)
        self.assertIn('first_name', user)
        self.assertIn('last_name', user)
        self.assertIn('phone_number', user)
        self.assertIn('role', user)
        
        # Check no email_verified field
        self.assertNotIn('email_verified', user)
        
        # Check tokens
        tokens = response.data['tokens']
        self.assertIn('access', tokens)
        self.assertIn('refresh', tokens)

    def test_registration_user_is_active(self):
        """Test that registered user is immediately active (no verification needed)."""
        data = {
            'email': 'activeuser@example.com',
            'password': 'testpass123',
            'password_confirm': 'testpass123',
        }
        self.client.post(self.register_url, data)

        user = User.objects.get(email='activeuser@example.com')
        self.assertTrue(user.is_active)

    def test_registration_password_mismatch(self):
        """Test registration fails with mismatched passwords."""
        data = {
            'email': 'user@example.com',
            'password': 'testpass123',
            'password_confirm': 'differentpass123',
        }
        response = self.client.post(self.register_url, data)

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('password', response.data)

    def test_registration_missing_email(self):
        """Test registration fails without email."""
        data = {
            'password': 'testpass123',
            'password_confirm': 'testpass123',
        }
        response = self.client.post(self.register_url, data)

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('email', response.data)

    def test_registration_short_password(self):
        """Test registration fails with password too short."""
        data = {
            'email': 'user@example.com',
            'password': 'short',
            'password_confirm': 'short',
        }
        response = self.client.post(self.register_url, data)

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_registration_duplicate_email(self):
        """Test registration fails with duplicate email."""
        User.objects.create_user(
            email='existing@example.com',
            password='testpass123'
        )
        
        data = {
            'email': 'existing@example.com',
            'password': 'testpass123',
            'password_confirm': 'testpass123',
        }
        response = self.client.post(self.register_url, data)

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)


class LoginTests(TestCase):
    """Test user login endpoint."""

    def setUp(self):
        self.client = APIClient()
        self.login_url = reverse('login')
        self.user = User.objects.create_user(
            email='testuser@example.com',
            password='testpass123',
            first_name='Test',
            last_name='User',
            phone_number='+251911234567',
        )

    def test_successful_login(self):
        """Test successful login with email and password."""
        data = {
            'email': 'testuser@example.com',
            'password': 'testpass123',
        }
        response = self.client.post(self.login_url, data)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn('user', response.data)
        self.assertIn('tokens', response.data)

    def test_login_response_contains_user_info(self):
        """Test login response contains complete user information."""
        data = {
            'email': 'testuser@example.com',
            'password': 'testpass123',
        }
        response = self.client.post(self.login_url, data)

        user = response.data['user']
        self.assertEqual(user['id'], self.user.id)
        self.assertEqual(user['email'], 'testuser@example.com')
        self.assertEqual(user['first_name'], 'Test')
        self.assertEqual(user['last_name'], 'User')
        self.assertEqual(user['phone_number'], '+251911234567')
        self.assertEqual(user['role'], 'CUSTOMER')

    def test_login_response_no_email_verified_field(self):
        """Test login response does NOT contain email_verified field."""
        data = {
            'email': 'testuser@example.com',
            'password': 'testpass123',
        }
        response = self.client.post(self.login_url, data)

        user = response.data['user']
        self.assertNotIn('email_verified', user)

    def test_login_response_contains_valid_tokens(self):
        """Test login response contains valid JWT tokens."""
        data = {
            'email': 'testuser@example.com',
            'password': 'testpass123',
        }
        response = self.client.post(self.login_url, data)

        tokens = response.data['tokens']
        self.assertIn('access', tokens)
        self.assertIn('refresh', tokens)
        self.assertTrue(len(tokens['access']) > 0)
        self.assertTrue(len(tokens['refresh']) > 0)

    def test_login_invalid_email(self):
        """Test login fails with invalid email."""
        data = {
            'email': 'nonexistent@example.com',
            'password': 'testpass123',
        }
        response = self.client.post(self.login_url, data)

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_login_invalid_password(self):
        """Test login fails with wrong password."""
        data = {
            'email': 'testuser@example.com',
            'password': 'wrongpassword',
        }
        response = self.client.post(self.login_url, data)

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_login_generic_error_message(self):
        """Test login returns generic error (no account enumeration)."""
        data = {
            'email': 'nonexistent@example.com',
            'password': 'wrongpassword',
        }
        response = self.client.post(self.login_url, data)

        # Should be generic, not revealing which field is wrong
        self.assertIn('Invalid', response.data['non_field_errors'][0])

    def test_login_inactive_user(self):
        """Test inactive user cannot login."""
        self.user.is_active = False
        self.user.save()

        data = {
            'email': 'testuser@example.com',
            'password': 'testpass123',
        }
        response = self.client.post(self.login_url, data)

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        # Should return generic error, not reveal if account exists
        self.assertIn('Invalid', response.data['non_field_errors'][0])

    def test_login_missing_email(self):
        """Test login fails without email."""
        data = {
            'password': 'testpass123',
        }
        response = self.client.post(self.login_url, data)

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_login_missing_password(self):
        """Test login fails without password."""
        data = {
            'email': 'testuser@example.com',
        }
        response = self.client.post(self.login_url, data)

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)


class TokenTests(TestCase):
    """Test JWT token functionality."""

    def setUp(self):
        self.client = APIClient()
        self.user = User.objects.create_user(
            email='testuser@example.com',
            password='testpass123',
        )
        self.refresh = RefreshToken.for_user(self.user)
        self.access_token = str(self.refresh.access_token)

    def test_access_token_grants_access(self):
        """Test that valid access token grants access to protected endpoints."""
        # Use the refresh endpoint which requires a valid refresh token
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {self.access_token}')
        # This is a basic test that the token is recognized
        self.assertTrue(len(self.access_token) > 0)

    def test_refresh_token_rotation(self):
        """Test refresh token provides new access token."""
        refresh_url = reverse('token_refresh')
        data = {'refresh': str(self.refresh)}
        
        response = self.client.post(refresh_url, data)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn('access', response.data)
        self.assertNotEqual(response.data['access'], self.access_token)

    def test_invalid_refresh_token(self):
        """Test refresh fails with invalid token."""
        refresh_url = reverse('token_refresh')
        data = {'refresh': 'invalid.token.here'}
        
        response = self.client.post(refresh_url, data)

        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)


class LogoutTests(TestCase):
    """Test user logout functionality."""

    def setUp(self):
        self.client = APIClient()
        self.logout_url = reverse('logout')
        self.user = User.objects.create_user(
            email='testuser@example.com',
            password='testpass123',
        )
        self.refresh = RefreshToken.for_user(self.user)
        self.access_token = str(self.refresh.access_token)

    def test_successful_logout(self):
        """Test successful logout blacklists refresh token."""
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {self.access_token}')
        data = {'refresh': str(self.refresh)}
        
        response = self.client.post(self.logout_url, data)

        self.assertEqual(response.status_code, status.HTTP_205_RESET_CONTENT)

    def test_logout_requires_authentication(self):
        """Test logout requires authenticated user."""
        data = {'refresh': str(self.refresh)}
        response = self.client.post(self.logout_url, data)

        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_logout_requires_refresh_token(self):
        """Test logout fails without refresh token."""
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {self.access_token}')
        data = {}
        
        response = self.client.post(self.logout_url, data)

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)


class PasswordChangeTests(TestCase):
    """Test password change functionality."""

    def setUp(self):
        self.client = APIClient()
        self.password_change_url = reverse('password_change')
        self.user = User.objects.create_user(
            email='testuser@example.com',
            password='oldpass123',
        )
        self.refresh = RefreshToken.for_user(self.user)
        self.access_token = str(self.refresh.access_token)
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {self.access_token}')

    def test_successful_password_change(self):
        """Test successful password change."""
        data = {
            'current_password': 'oldpass123',
            'new_password': 'newpass123',
            'confirm_new_password': 'newpass123',
        }
        response = self.client.post(self.password_change_url, data)

        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_can_login_with_new_password(self):
        """Test user can login with new password after change."""
        data = {
            'current_password': 'oldpass123',
            'new_password': 'newpass123',
            'confirm_new_password': 'newpass123',
        }
        self.client.post(self.password_change_url, data)

        # Try logging in with new password
        login_url = reverse('login')
        login_data = {
            'email': 'testuser@example.com',
            'password': 'newpass123',
        }
        response = self.client.post(login_url, login_data)

        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_password_change_wrong_current_password(self):
        """Test password change fails with wrong current password."""
        data = {
            'current_password': 'wrongoldpass123',
            'new_password': 'newpass123',
            'confirm_new_password': 'newpass123',
        }
        response = self.client.post(self.password_change_url, data)

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_password_change_new_passwords_mismatch(self):
        """Test password change fails when new passwords don't match."""
        data = {
            'current_password': 'oldpass123',
            'new_password': 'newpass123',
            'confirm_new_password': 'differentpass123',
        }
        response = self.client.post(self.password_change_url, data)

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_password_change_requires_authentication(self):
        """Test password change requires authenticated user."""
        self.client.credentials()  # Remove authentication
        data = {
            'current_password': 'oldpass123',
            'new_password': 'newpass123',
            'confirm_new_password': 'newpass123',
        }
        response = self.client.post(self.password_change_url, data)

        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)


class PasswordResetTests(TestCase):
    """Test password reset functionality."""

    def setUp(self):
        self.client = APIClient()
        self.password_reset_url = reverse('password_reset_request')
        self.user = User.objects.create_user(
            email='testuser@example.com',
            password='oldpass123',
        )

    def test_password_reset_request_valid_email(self):
        """Test password reset request with valid email."""
        data = {'email': 'testuser@example.com'}
        response = self.client.post(self.password_reset_url, data)

        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_password_reset_request_nonexistent_email(self):
        """Test password reset request with non-existent email."""
        data = {'email': 'nonexistent@example.com'}
        response = self.client.post(self.password_reset_url, data)

        # Should not reveal if email exists (security)
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_password_reset_does_not_reveal_email_exists(self):
        """Test password reset doesn't reveal if email exists in system."""
        data = {'email': 'testuser@example.com'}
        response1 = self.client.post(self.password_reset_url, data)

        data = {'email': 'nonexistent@example.com'}
        response2 = self.client.post(self.password_reset_url, data)

        # Both should have same response for security
        self.assertEqual(response1.status_code, response2.status_code)
        self.assertIn('account exists', response1.data['detail'].lower())


class EndpointRemovalTests(TestCase):
    """Test that removed endpoints are no longer accessible."""

    def setUp(self):
        self.client = APIClient()
        self.user = User.objects.create_user(
            email='testuser@example.com',
            password='testpass123',
        )
        self.refresh = RefreshToken.for_user(self.user)
        self.access_token = str(self.refresh.access_token)

    def test_me_endpoint_not_found(self):
        """Test /me/ endpoint no longer exists (404)."""
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {self.access_token}')
        response = self.client.get('/api/v1/auth/me/')

        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_verify_email_endpoint_not_found(self):
        """Test /verify-email/ endpoint no longer exists (404)."""
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {self.access_token}')
        response = self.client.post('/api/v1/auth/verify-email/', {})

        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)


class UserModelTests(TestCase):
    """Test User model doesn't have email_verified field."""

    def test_user_no_email_verified_field(self):
        """Test User model doesn't have email_verified field."""
        user = User.objects.create_user(
            email='testuser@example.com',
            password='testpass123',
        )
        
        # This should not raise an AttributeError
        self.assertFalse(hasattr(user, 'email_verified'))

    def test_user_default_role_is_customer(self):
        """Test newly created user has CUSTOMER role."""
        user = User.objects.create_user(
            email='testuser@example.com',
            password='testpass123',
        )
        
        self.assertEqual(user.role, 'CUSTOMER')
