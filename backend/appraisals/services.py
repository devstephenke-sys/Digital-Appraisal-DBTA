from decimal import Decimal, getcontext
from typing import Dict, List, Optional, Tuple
from django.db import transaction
from .models import Appraisal, EmployeeRating, SupervisorRating, SectionResult, FinalScore, Section, PerformanceIndicator


# Set precision for decimal calculations
getcontext().prec = 10


class ScoringEngine:
    """
    Scoring engine for calculating appraisal scores based on the approved formulas.
    
    Formula: Weighted Score = (Rating / Max_Rating) * Weight_Max
    Section Score = SUM(Weighted Scores for all indicators in section)
    Overall Score = Section A Score + Section B Score + Section C Score
    """
    
    # Rating bands based on the documented scoring audit
    RATING_BANDS = [
        (Decimal('90'), Decimal('100'), 'Outstanding'),
        (Decimal('80'), Decimal('89'), 'Very Good'),
        (Decimal('70'), Decimal('79'), 'Good'),
        (Decimal('60'), Decimal('69'), 'Needs Improvement'),
        (Decimal('0'), Decimal('59'), 'Unsatisfactory'),
    ]
    
    @staticmethod
    def validate_rating(rating: Optional[Decimal], section_code: str) -> bool:
        """
        Validate that a rating is within the allowed range for the section.
        
        Args:
            rating: The rating value to validate
            section_code: The section code ('A', 'B', or 'C')
            
        Returns:
            True if the rating is valid, False otherwise
        """
        if rating is None:
            return False
        
        rating_ranges = {
            'A': (Decimal('0'), Decimal('5')),
            'B': (Decimal('0'), Decimal('4')),
            'C': (Decimal('0'), Decimal('1')),
        }
        
        if section_code not in rating_ranges:
            return False
        
        min_rating, max_rating = rating_ranges[section_code]
        return min_rating <= rating <= max_rating
    
    @staticmethod
    def calculate_weighted_score(rating: Decimal, max_rating: Decimal, weight_max: Decimal) -> Decimal:
        """
        Calculate the weighted score for a single indicator.
        
        Formula: (Rating / Max_Rating) * Weight_Max
        
        Args:
            rating: The supervisor rating
            max_rating: The maximum possible rating for this section
            weight_max: The maximum weight for this indicator
            
        Returns:
            The weighted score
        """
        if max_rating == 0:
            return Decimal('0')
        
        return (rating / max_rating) * weight_max
    
    @staticmethod
    def calculate_section_score(indicator_scores: List[Decimal]) -> Decimal:
        """
        Calculate the total score for a section by summing weighted indicator scores.
        
        Args:
            indicator_scores: List of weighted scores for indicators in the section
            
        Returns:
            The total section score
        """
        return sum(indicator_scores, Decimal('0'))
    
    @staticmethod
    def calculate_overall_score(section_scores: Dict[str, Decimal]) -> Decimal:
        """
        Calculate the overall score by summing section scores.
        
        Args:
            section_scores: Dictionary of section codes to their scores
            
        Returns:
            The overall score
        """
        return sum(section_scores.values(), Decimal('0'))
    
    @staticmethod
    def classify_score(overall_score: Decimal) -> str:
        """
        Classify the overall score into a performance band.
        
        Args:
            overall_score: The overall score (0-100)
            
        Returns:
            The classification (e.g., 'Outstanding', 'Very Good', etc.)
        """
        for min_score, max_score, classification in ScoringEngine.RATING_BANDS:
            if min_score <= overall_score <= max_score:
                return classification
        return 'Unsatisfactory'
    
    @classmethod
    def calculate_appraisal_score(cls, appraisal: Appraisal) -> Tuple[Optional[Decimal], Optional[str], Dict]:
        """
        Calculate the final score for an appraisal.
        
        This method:
        1. Validates that all supervisor ratings are present
        2. Calculates weighted scores for each indicator
        3. Sums weighted scores to get section scores
        4. Sums section scores to get overall score
        5. Classifies the overall score
        
        Args:
            appraisal: The appraisal to score
            
        Returns:
            Tuple of (overall_score, classification, calculation_details)
            Returns (None, None, error_details) if scoring cannot be completed
        """
        if not appraisal.template_version:
            return None, None, {'error': 'No template version assigned'}
        
        # Get all sections for this template version
        sections = Section.objects.filter(template_version=appraisal.template_version).order_by('order_index')
        
        section_scores = {}
        calculation_details = {}
        missing_ratings = []
        
        for section in sections:
            section_code = section.section_code
            indicator_scores = []
            section_details = {
                'section_name': section.section_name,
                'weight': float(section.weight),
                'indicators': []
            }
            
            # Get all performance indicators for this section
            indicators = PerformanceIndicator.objects.filter(section=section).order_by('order_index')
            
            for indicator in indicators:
                # Get the supervisor rating for this indicator
                try:
                    supervisor_rating = SupervisorRating.objects.get(
                        appraisal=appraisal,
                        indicator=indicator
                    )
                except SupervisorRating.DoesNotExist:
                    missing_ratings.append({
                        'section': section_code,
                        'indicator': indicator.indicator_text
                    })
                    continue
                
                rating = supervisor_rating.rating
                
                # Validate the rating
                if not cls.validate_rating(rating, section_code):
                    missing_ratings.append({
                        'section': section_code,
                        'indicator': indicator.indicator_text,
                        'reason': f'Invalid rating: {rating}'
                    })
                    continue
                
                # Calculate weighted score
                max_rating = Decimal(str(section.rating_max))
                weight_max = Decimal(str(indicator.weight)) if indicator.weight else Decimal('0')
                
                weighted_score = cls.calculate_weighted_score(rating, max_rating, weight_max)
                indicator_scores.append(weighted_score)
                
                section_details['indicators'].append({
                    'indicator_text': indicator.indicator_text,
                    'rating': float(rating),
                    'weight': float(weight_max) if weight_max else 0,
                    'weighted_score': float(weighted_score)
                })
            
            # Calculate section score
            section_score = cls.calculate_section_score(indicator_scores)
            section_scores[section_code] = section_score
            section_details['section_score'] = float(section_score)
            calculation_details[section_code] = section_details
        
        # Check if there are any missing ratings
        if missing_ratings:
            return None, None, {
                'error': 'Missing or invalid ratings',
                'missing_ratings': missing_ratings
            }
        
        # Calculate overall score
        overall_score = cls.calculate_overall_score(section_scores)
        classification = cls.classify_score(overall_score)
        
        calculation_details['overall_score'] = float(overall_score)
        calculation_details['classification'] = classification
        
        return overall_score, classification, calculation_details
    
    @classmethod
    @transaction.atomic
    def save_appraisal_score(cls, appraisal: Appraisal) -> Tuple[bool, str, Optional[FinalScore]]:
        """
        Calculate and save the final score for an appraisal.
        
        Args:
            appraisal: The appraisal to score
            
        Returns:
            Tuple of (success, message, final_score_object)
        """
        overall_score, classification, calculation_details = cls.calculate_appraisal_score(appraisal)
        
        if overall_score is None:
            error_msg = calculation_details.get('error', 'Unknown error')
            return False, error_msg, None
        
        # Save section results
        sections = Section.objects.filter(template_version=appraisal.template_version).order_by('order_index')
        
        for section in sections:
            section_code = section.section_code
            if section_code in calculation_details:
                SectionResult.objects.update_or_create(
                    appraisal=appraisal,
                    section=section,
                    defaults={
                        'raw_score': calculation_details[section_code].get('section_score'),
                        'weighted_score': calculation_details[section_code].get('section_score'),
                        'max_score': Decimal(str(section.weight * 100)),
                    }
                )
        
        # Save final score
        final_score, created = FinalScore.objects.update_or_create(
            appraisal=appraisal,
            defaults={
                'overall_score': overall_score,
                'classification': classification,
                'template_version': appraisal.template_version,
                'calculation_snapshot': calculation_details,
            }
        )
        
        return True, 'Score calculated successfully', final_score
