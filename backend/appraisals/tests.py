from decimal import Decimal
from django.test import TestCase
from django.contrib.auth.models import User
from users.models import Department, JobRole, UserProfile
from templates.models import AppraisalTemplate, TemplateVersion, Section, PerformanceIndicator, RatingBand
from appraisals.models import Appraisal, AppraisalCycle, SupervisorRating
from appraisals.services import ScoringEngine


class ScoringEngineTests(TestCase):
    """Unit tests for the scoring engine."""
    
    def setUp(self):
        """Set up test data."""
        # Create users
        self.employee_user = User.objects.create_user(
            username='employee',
            email='employee@test.com',
            first_name='John',
            last_name='Doe'
        )
        self.supervisor_user = User.objects.create_user(
            username='supervisor',
            email='supervisor@test.com',
            first_name='Jane',
            last_name='Smith'
        )
        
        # Create department and job role
        self.department = Department.objects.create(name='IT', code='IT')
        self.job_role = JobRole.objects.create(name='Developer', code='DEV')
        
        # Create user profiles
        self.employee_profile = UserProfile.objects.create(
            user=self.employee_user,
            employee_id='EMP001',
            department=self.department,
            job_role=self.job_role,
            supervisor=self.supervisor_user
        )
        
        # Create appraisal cycle
        self.cycle = AppraisalCycle.objects.create(
            name='2026 Annual',
            start_date='2026-01-01',
            end_date='2026-12-31'
        )
        
        # Create template
        self.template = AppraisalTemplate.objects.create(
            name='Developer Template',
            job_role=self.job_role
        )
        
        # Create template version
        self.template_version = TemplateVersion.objects.create(
            template=self.template,
            version_number='1.0',
            effective_date='2026-01-01',
            is_active=True
        )
        
        # Create sections
        self.section_a = Section.objects.create(
            template_version=self.template_version,
            section_code='A',
            section_name='Key Performance Areas',
            weight=Decimal('0.80'),
            rating_min=Decimal('0'),
            rating_max=Decimal('5'),
            order_index=0
        )
        
        self.section_b = Section.objects.create(
            template_version=self.template_version,
            section_code='B',
            section_name='Professional Competencies',
            weight=Decimal('0.15'),
            rating_min=Decimal('0'),
            rating_max=Decimal('4'),
            order_index=1
        )
        
        self.section_c = Section.objects.create(
            template_version=self.template_version,
            section_code='C',
            section_name='DBTA Values & Work Ethics',
            weight=Decimal('0.05'),
            rating_min=Decimal('0'),
            rating_max=Decimal('1'),
            order_index=2
        )
        
        # Create performance indicators
        self.indicator_a1 = PerformanceIndicator.objects.create(
            section=self.section_a,
            indicator_text='Code quality',
            weight=Decimal('0.20'),
            order_index=0
        )
        
        self.indicator_a2 = PerformanceIndicator.objects.create(
            section=self.section_a,
            indicator_text='Task completion',
            weight=Decimal('0.20'),
            order_index=1
        )
        
        self.indicator_b1 = PerformanceIndicator.objects.create(
            section=self.section_b,
            indicator_text='Communication',
            weight=Decimal('0.05'),
            order_index=0
        )
        
        self.indicator_c1 = PerformanceIndicator.objects.create(
            section=self.section_c,
            indicator_text='Integrity',
            weight=Decimal('0.02'),
            order_index=0
        )
        
        # Create rating bands
        RatingBand.objects.create(
            template_version=self.template_version,
            min_score=Decimal('90'),
            max_score=Decimal('100'),
            classification='Outstanding',
            order_index=0
        )
        RatingBand.objects.create(
            template_version=self.template_version,
            min_score=Decimal('80'),
            max_score=Decimal('89'),
            classification='Very Good',
            order_index=1
        )
        RatingBand.objects.create(
            template_version=self.template_version,
            min_score=Decimal('70'),
            max_score=Decimal('79'),
            classification='Good',
            order_index=2
        )
        RatingBand.objects.create(
            template_version=self.template_version,
            min_score=Decimal('60'),
            max_score=Decimal('69'),
            classification='Needs Improvement',
            order_index=3
        )
        RatingBand.objects.create(
            template_version=self.template_version,
            min_score=Decimal('0'),
            max_score=Decimal('59'),
            classification='Unsatisfactory',
            order_index=4
        )
        
        # Create appraisal
        self.appraisal = Appraisal.objects.create(
            employee=self.employee_user,
            supervisor=self.supervisor_user,
            cycle=self.cycle,
            template_version=self.template_version,
            status='DRAFT'
        )
    
    def test_validate_rating_section_a(self):
        """Test rating validation for Section A (0-5)."""
        self.assertTrue(ScoringEngine.validate_rating(Decimal('3'), 'A'))
        self.assertTrue(ScoringEngine.validate_rating(Decimal('0'), 'A'))
        self.assertTrue(ScoringEngine.validate_rating(Decimal('5'), 'A'))
        self.assertFalse(ScoringEngine.validate_rating(Decimal('6'), 'A'))
        self.assertFalse(ScoringEngine.validate_rating(Decimal('-1'), 'A'))
        self.assertFalse(ScoringEngine.validate_rating(None, 'A'))
    
    def test_validate_rating_section_b(self):
        """Test rating validation for Section B (0-4)."""
        self.assertTrue(ScoringEngine.validate_rating(Decimal('3'), 'B'))
        self.assertTrue(ScoringEngine.validate_rating(Decimal('0'), 'B'))
        self.assertTrue(ScoringEngine.validate_rating(Decimal('4'), 'B'))
        self.assertFalse(ScoringEngine.validate_rating(Decimal('5'), 'B'))
        self.assertFalse(ScoringEngine.validate_rating(None, 'B'))
    
    def test_validate_rating_section_c(self):
        """Test rating validation for Section C (0-1)."""
        self.assertTrue(ScoringEngine.validate_rating(Decimal('0.5'), 'C'))
        self.assertTrue(ScoringEngine.validate_rating(Decimal('0'), 'C'))
        self.assertTrue(ScoringEngine.validate_rating(Decimal('1'), 'C'))
        self.assertFalse(ScoringEngine.validate_rating(Decimal('1.5'), 'C'))
        self.assertFalse(ScoringEngine.validate_rating(None, 'C'))
    
    def test_calculate_weighted_score(self):
        """Test weighted score calculation."""
        # Formula: (Rating / Max_Rating) * Weight_Max
        # Example: (4 / 5) * 4 = 3.2
        result = ScoringEngine.calculate_weighted_score(
            Decimal('4'),
            Decimal('5'),
            Decimal('4')
        )
        self.assertEqual(result, Decimal('3.2'))
    
    def test_calculate_section_score(self):
        """Test section score calculation."""
        scores = [Decimal('3.2'), Decimal('4.0'), Decimal('2.4')]
        result = ScoringEngine.calculate_section_score(scores)
        self.assertEqual(result, Decimal('9.6'))
    
    def test_calculate_overall_score(self):
        """Test overall score calculation."""
        section_scores = {
            'A': Decimal('80'),
            'B': Decimal('15'),
            'C': Decimal('5')
        }
        result = ScoringEngine.calculate_overall_score(section_scores)
        self.assertEqual(result, Decimal('100'))
    
    def test_classify_score(self):
        """Test score classification."""
        self.assertEqual(ScoringEngine.classify_score(Decimal('95')), 'Outstanding')
        self.assertEqual(ScoringEngine.classify_score(Decimal('85')), 'Very Good')
        self.assertEqual(ScoringEngine.classify_score(Decimal('75')), 'Good')
        self.assertEqual(ScoringEngine.classify_score(Decimal('65')), 'Needs Improvement')
        self.assertEqual(ScoringEngine.classify_score(Decimal('50')), 'Unsatisfactory')
    
    def test_calculate_appraisal_score_complete(self):
        """Test complete appraisal scoring with all ratings."""
        # Add supervisor ratings
        SupervisorRating.objects.create(
            appraisal=self.appraisal,
            indicator=self.indicator_a1,
            rating=Decimal('5')
        )
        SupervisorRating.objects.create(
            appraisal=self.appraisal,
            indicator=self.indicator_a2,
            rating=Decimal('4')
        )
        SupervisorRating.objects.create(
            appraisal=self.appraisal,
            indicator=self.indicator_b1,
            rating=Decimal('4')
        )
        SupervisorRating.objects.create(
            appraisal=self.appraisal,
            indicator=self.indicator_c1,
            rating=Decimal('1')
        )
        
        overall_score, classification, details = ScoringEngine.calculate_appraisal_score(self.appraisal)
        
        self.assertIsNotNone(overall_score)
        self.assertIsNotNone(classification)
        self.assertIn('overall_score', details)
        self.assertIn('classification', details)
    
    def test_calculate_appraisal_score_missing_ratings(self):
        """Test appraisal scoring with missing ratings."""
        # Only add one rating, leave others missing
        SupervisorRating.objects.create(
            appraisal=self.appraisal,
            indicator=self.indicator_a1,
            rating=Decimal('5')
        )
        
        overall_score, classification, details = ScoringEngine.calculate_appraisal_score(self.appraisal)
        
        self.assertIsNone(overall_score)
        self.assertIsNone(classification)
        self.assertIn('error', details)
        self.assertIn('missing_ratings', details)
    
    def test_calculate_appraisal_score_invalid_rating(self):
        """Test appraisal scoring with invalid rating."""
        # Add a rating outside the valid range
        SupervisorRating.objects.create(
            appraisal=self.appraisal,
            indicator=self.indicator_a1,
            rating=Decimal('6')  # Invalid for Section A (max is 5)
        )
        
        overall_score, classification, details = ScoringEngine.calculate_appraisal_score(self.appraisal)
        
        self.assertIsNone(overall_score)
        self.assertIsNone(classification)
        self.assertIn('error', details)
