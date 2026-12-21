from django.db import models
from django.contrib.auth.models import User
from appraisals.models import Appraisal

class DevelopmentPlanGenerator:
    """Auto-generate development plans based on appraisal results"""
    
    @staticmethod
    def generate_for_appraisal(appraisal):
        """
        Generate a development plan based on appraisal results
        """
        if not appraisal.final_score:
            return None
        
        # Get all ratings from the appraisal
        strengths = []
        areas_for_improvement = []
        development_goals = []
        recommended_training = []
        
        # Analyze Section A (Key Performance Areas)
        for section_result in appraisal.section_results.filter(section__section_code='A'):
            for rating in appraisal.employee_ratings.filter(indicator__section=section_result.section):
                score = rating.self_rating if rating.self_rating else 0
                indicator = rating.indicator.indicator_text
                
                if score >= 4:
                    strengths.append(f"Strong performance in: {indicator}")
                elif score <= 2:
                    areas_for_improvement.append(f"Needs improvement in: {indicator}")
                    development_goals.append({
                        'goal': f"Improve performance in {indicator}",
                        'deadline': '6 months',
                        'priority': 'High' if score <= 1 else 'Medium'
                    })
        
        # Analyze Section B (Professional Competencies)
        for section_result in appraisal.section_results.filter(section__section_code='B'):
            for rating in appraisal.employee_ratings.filter(indicator__section=section_result.section):
                score = rating.self_rating if rating.self_rating else 0
                competency = rating.indicator.indicator_text
                
                if score >= 3:
                    strengths.append(f"Strong competency in: {competency}")
                elif score <= 2:
                    areas_for_improvement.append(f"Competency development needed: {competency}")
                    development_goals.append({
                        'goal': f"Develop {competency} skills",
                        'deadline': '3 months',
                        'priority': 'Medium'
                    })
                    recommended_training.append({
                        'title': f"{competency} Training",
                        'type': 'Workshop',
                        'recommended_by': 'Supervisor'
                    })
        
        # Generate overall summary based on final score
        final_score = float(appraisal.final_score)
        if final_score >= 4.5:
            strengths.append("Outstanding overall performance - exceeds expectations consistently")
        elif final_score >= 3.5:
            strengths.append("Good overall performance - meets and often exceeds expectations")
        elif final_score >= 2.5:
            areas_for_improvement.append("Overall performance needs improvement to meet standards")
        else:
            areas_for_improvement.append("Performance below expectations - requires significant improvement")
        
        # Build the development plan
        from appraisals.models import DevelopmentPlan
        
        plan, created = DevelopmentPlan.objects.get_or_create(
            appraisal=appraisal,
            defaults={
                'strengths': '\n'.join(strengths) if strengths else 'No specific strengths identified',
                'areas_for_improvement': '\n'.join(areas_for_improvement) if areas_for_improvement else 'No specific areas for improvement identified',
                'development_goals': development_goals,
                'recommended_training': recommended_training
            }
        )
        
        if not created:
            # Update existing plan
            plan.strengths = '\n'.join(strengths) if strengths else 'No specific strengths identified'
            plan.areas_for_improvement = '\n'.join(areas_for_improvement) if areas_for_improvement else 'No specific areas for improvement identified'
            plan.development_goals = development_goals
            plan.recommended_training = recommended_training
            plan.save()
        
        return plan
