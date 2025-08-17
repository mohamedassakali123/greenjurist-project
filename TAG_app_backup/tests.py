from django.test import TestCase, Client
from django.urls import reverse
from django.contrib.auth import get_user_model
from django.core.files.uploadedfile import SimpleUploadedFile
from django.core.exceptions import ValidationError
from .models import Commune, LegalTheme, InterventionRequest, RequestAttachment
from .forms import RequestForm

User = get_user_model()


class ModelsTestCase(TestCase):
    def setUp(self):
        # Create test data
        self.commune = Commune.objects.create(
            nom="Test Commune",
            region="Test Region"
        )
        
        self.theme = LegalTheme.objects.create(
            nom="Test Theme",
            description="Test Description"
        )
        
        self.admin_user = User.objects.create_user(
            username="admin",
            password="testpass123",
            role="admin"
        )
        
        self.jurist_user = User.objects.create_user(
            username="jurist",
            password="testpass123",
            role="jurist"
        )
        
        self.mayor_user = User.objects.create_user(
            username="mayor",
            password="testpass123",
            role="mayor",
            commune=self.commune
        )

    def test_commune_str(self):
        """Test Commune __str__ method"""
        self.assertEqual(str(self.commune), "Test Commune")

    def test_legal_theme_str(self):
        """Test LegalTheme __str__ method"""
        self.assertEqual(str(self.theme), "Test Theme")

    def test_user_role_methods(self):
        """Test user role helper methods"""
        self.assertTrue(self.admin_user.is_admin())
        self.assertTrue(self.jurist_user.is_jurist())
        self.assertTrue(self.mayor_user.is_mayor())
        self.assertFalse(self.mayor_user.is_admin())

    def test_intervention_request_creation(self):
        """Test InterventionRequest creation"""
        request = InterventionRequest.objects.create(
            titre="Test Request",
            objet="Test Object",
            description="Test Description",
            theme=self.theme,
            commune=self.commune,
            creator=self.mayor_user
        )
        self.assertEqual(str(request), "Test Request - Test Commune")

    def test_request_permissions(self):
        """Test request permission methods"""
        request = InterventionRequest.objects.create(
            titre="Test Request",
            objet="Test Object",
            description="Test Description",
            theme=self.theme,
            commune=self.commune,
            creator=self.mayor_user
        )
        
        # Admin can modify any request
        self.assertTrue(request.can_be_modified_by(self.admin_user))
        
        # Jurist can modify any request
        self.assertTrue(request.can_be_modified_by(self.jurist_user))
        
        # Mayor can modify requests from their commune
        self.assertTrue(request.can_be_modified_by(self.mayor_user))
        
        # Only jurist and admin can respond
        self.assertTrue(request.can_be_responded_by(self.jurist_user))
        self.assertTrue(request.can_be_responded_by(self.admin_user))
        self.assertFalse(request.can_be_responded_by(self.mayor_user))


class ViewsTestCase(TestCase):
    def setUp(self):
        self.client = Client()
        
        # Create test data
        self.commune = Commune.objects.create(
            nom="Test Commune",
            region="Test Region"
        )
        
        self.theme = LegalTheme.objects.create(
            nom="Test Theme",
            description="Test Description"
        )
        
        self.admin_user = User.objects.create_user(
            username="admin",
            password="testpass123",
            role="admin"
        )
        
        self.jurist_user = User.objects.create_user(
            username="jurist",
            password="testpass123",
            role="jurist"
        )
        
        self.mayor_user = User.objects.create_user(
            username="mayor",
            password="testpass123",
            role="mayor",
            commune=self.commune
        )

    def test_root_redirect_unauthenticated(self):
        """Test root URL redirects unauthenticated users to login"""
        response = self.client.get('/')
        self.assertRedirects(response, '/login/')

    def test_root_redirect_admin(self):
        """Test root URL redirects admin to admin dashboard"""
        self.client.login(username="admin", password="testpass123")
        response = self.client.get('/')
        self.assertRedirects(response, '/dashboard/admin/')

    def test_root_redirect_jurist(self):
        """Test root URL redirects jurist to jurist dashboard"""
        self.client.login(username="jurist", password="testpass123")
        response = self.client.get('/')
        self.assertRedirects(response, '/dashboard/jurist/')

    def test_root_redirect_mayor(self):
        """Test root URL redirects mayor to mayor dashboard"""
        self.client.login(username="mayor", password="testpass123")
        response = self.client.get('/')
        self.assertRedirects(response, '/dashboard/mayor/')

    def test_admin_dashboard_access(self):
        """Test admin dashboard access"""
        self.client.login(username="admin", password="testpass123")
        response = self.client.get('/dashboard/admin/')
        self.assertEqual(response.status_code, 200)

    def test_jurist_dashboard_access(self):
        """Test jurist dashboard access"""
        self.client.login(username="jurist", password="testpass123")
        response = self.client.get('/dashboard/jurist/')
        self.assertEqual(response.status_code, 200)

    def test_mayor_dashboard_access(self):
        """Test mayor dashboard access"""
        self.client.login(username="mayor", password="testpass123")
        response = self.client.get('/dashboard/mayor/')
        self.assertEqual(response.status_code, 200)

    def test_unauthorized_access(self):
        """Test unauthorized access to dashboards"""
        # Try to access admin dashboard as mayor
        self.client.login(username="mayor", password="testpass123")
        response = self.client.get('/dashboard/admin/')
        self.assertEqual(response.status_code, 403)

    def test_request_list_access(self):
        """Test request list access"""
        self.client.login(username="admin", password="testpass123")
        response = self.client.get('/requests/')
        self.assertEqual(response.status_code, 200)

    def test_request_creation_access(self):
        """Test request creation access"""
        self.client.login(username="mayor", password="testpass123")
        response = self.client.get('/requests/new/')
        self.assertEqual(response.status_code, 200)


class FormsTestCase(TestCase):
    def setUp(self):
        # Create test data
        self.commune = Commune.objects.create(
            nom="Test Commune",
            region="Test Region"
        )
        
        self.theme = LegalTheme.objects.create(
            nom="Test Theme",
            description="Test Description"
        )
        
        self.mayor_user = User.objects.create_user(
            username="mayor",
            password="testpass123",
            role="mayor",
            commune=self.commune
        )

    def test_request_form_valid(self):
        """Test RequestForm with valid data"""
        form_data = {
            'titre': 'Test Request',
            'objet': 'Test Object',
            'description': 'Test Description',
            'theme': self.theme.id,
            'commune': self.commune.id,
            'priority': 'moyenne',
            'is_urgent': False,
            'is_draft': True,
        }
        
        form = RequestForm(data=form_data, user=self.mayor_user)
        self.assertTrue(form.is_valid())

    def test_request_form_invalid(self):
        """Test RequestForm with invalid data"""
        form_data = {
            'titre': '',  # Required field
            'objet': 'Test Object',
            'description': 'Test Description',
            'theme': self.theme.id,
            'commune': self.commune.id,
        }
        
        form = RequestForm(data=form_data, user=self.mayor_user)
        self.assertFalse(form.is_valid())
        self.assertIn('titre', form.errors)

    def test_file_validation(self):
        """Test file upload validation"""
        # Create a valid file
        valid_file = SimpleUploadedFile(
            "test.pdf",
            b"file_content",
            content_type="application/pdf"
        )
        
        form_data = {
            'titre': 'Test Request',
            'objet': 'Test Object',
            'description': 'Test Description',
            'theme': self.theme.id,
            'commune': self.commune.id,
            'priority': 'moyenne',
        }
        
        files = {
            'attachments': [valid_file]
        }
        
        form = RequestForm(data=form_data, files=files, user=self.mayor_user)
        self.assertTrue(form.is_valid())

    def test_invalid_file_type(self):
        """Test invalid file type validation"""
        # Create an invalid file
        invalid_file = SimpleUploadedFile(
            "test.exe",
            b"file_content",
            content_type="application/x-msdownload"
        )
        
        form_data = {
            'titre': 'Test Request',
            'objet': 'Test Object',
            'description': 'Test Description',
            'theme': self.theme.id,
            'commune': self.commune.id,
            'priority': 'moyenne',
        }
        
        files = {
            'attachments': [invalid_file]
        }
        
        form = RequestForm(data=form_data, files=files, user=self.mayor_user)
        self.assertFalse(form.is_valid())
        self.assertIn('attachments', form.errors)


class FileValidationTestCase(TestCase):
    def setUp(self):
        self.commune = Commune.objects.create(
            nom="Test Commune",
            region="Test Region"
        )
        
        self.theme = LegalTheme.objects.create(
            nom="Test Theme",
            description="Test Description"
        )
        
        self.user = User.objects.create_user(
            username="testuser",
            password="testpass123",
            role="mayor",
            commune=self.commune
        )
        
        self.request = InterventionRequest.objects.create(
            titre="Test Request",
            objet="Test Object",
            description="Test Description",
            theme=self.theme,
            commune=self.commune,
            creator=self.user
        )

    def test_valid_file_attachment(self):
        """Test valid file attachment creation"""
        file = SimpleUploadedFile(
            "test.pdf",
            b"file_content",
            content_type="application/pdf"
        )
        
        attachment = RequestAttachment.objects.create(
            request=self.request,
            file=file,
            original_name="test.pdf",
            size=len(b"file_content")
        )
        
        self.assertEqual(attachment.original_name, "test.pdf")
        self.assertEqual(attachment.size, len(b"file_content"))

    def test_file_size_validation(self):
        """Test file size validation"""
        # Create a file larger than 10MB
        large_content = b"x" * (10 * 1024 * 1024 + 1)
        large_file = SimpleUploadedFile(
            "large.pdf",
            large_content,
            content_type="application/pdf"
        )
        
        with self.assertRaises(ValidationError):
            attachment = RequestAttachment(
                request=self.request,
                file=large_file,
                original_name="large.pdf",
                size=len(large_content)
            )
            attachment.full_clean()

    def test_file_extension_validation(self):
        """Test file extension validation"""
        invalid_file = SimpleUploadedFile(
            "test.exe",
            b"file_content",
            content_type="application/x-msdownload"
        )
        
        with self.assertRaises(ValidationError):
            attachment = RequestAttachment(
                request=self.request,
                file=invalid_file,
                original_name="test.exe",
                size=len(b"file_content")
            )
            attachment.full_clean()


class URLTestCase(TestCase):
    def setUp(self):
        self.client = Client()
        self.admin_user = User.objects.create_user(
            username="admin",
            password="testpass123",
            role="admin"
        )

    def test_url_patterns(self):
        """Test that all URL patterns are accessible"""
        self.client.login(username="admin", password="testpass123")
        
        # Test main URLs
        urls_to_test = [
            '/',
            '/login/',
            '/dashboard/admin/',
            '/requests/',
            '/admin/utilisateurs/',
            '/admin/statistiques/',
        ]
        
        for url in urls_to_test:
            response = self.client.get(url)
            self.assertIn(response.status_code, [200, 302, 403])

    def test_login_url(self):
        """Test login URL"""
        response = self.client.get('/login/')
        self.assertEqual(response.status_code, 200)

    def test_logout_url(self):
        """Test logout URL"""
        self.client.login(username="admin", password="testpass123")
        response = self.client.get('/logout/')
        self.assertEqual(response.status_code, 302)  # Redirect after logout
