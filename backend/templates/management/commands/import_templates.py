import json
import os
from django.core.management.base import BaseCommand
from django.conf import settings
from django.utils.dateparse import parse_date
from users.models import JobRole
from templates.models import AppraisalTemplate, TemplateVersion, Section, PerformanceIndicator, ScoringRule, RatingBand


class Command(BaseCommand):
    help = 'Import appraisal templates from full_criteria_extraction.json'

    def add_arguments(self, parser):
        parser.add_argument(
            '--file',
            type=str,
            default='../full_criteria_extraction.json',
            help='Path to the JSON file containing extracted criteria'
        )
        parser.add_argument(
            '--approve',
            action='store_true',
            help='Mark imported templates as approved'
        )

    def handle(self, *args, **options):
        file_path = options['file']
        approve = options['approve']

        # Resolve the file path relative to the project root
        if not os.path.isabs(file_path):
            # BASE_DIR is the backend directory, parent is the project root
            project_root = str(settings.BASE_DIR.parent)
            file_path = os.path.join(project_root, file_path.lstrip('./'))

        self.stdout.write(f'Reading templates from {file_path}')

        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
        except FileNotFoundError:
            self.stdout.write(self.style.ERROR(f'File not found: {file_path}'))
            return
        except json.JSONDecodeError as e:
            self.stdout.write(self.style.ERROR(f'Invalid JSON: {e}'))
            return

        # Extract unique job roles from filenames
        role_map = {
            'Assistant E-Learning.xlsx': 'Assistant E-Learning',
            'Assistant E-Learning 2.xlsx': 'Assistant E-Learning',
            'Communication Officer.xlsx': 'Communication Officer',
            'Driver and Logistics.xlsx': 'Driver and Logistics',
            'Elearning Officer.xlsx': 'Elearning Officer',
            'Elearning Officer 2.xlsx': 'Elearning Officer',
            'Finance Officer.xlsx': 'Finance Officer',
            'IT SUPPORT OFFICER.xlsx': 'IT Support Officer',
            'MONITORING OFFICER.xlsx': 'Monitoring Officer',
            'OFFICE ASSISTANT.xlsx': 'Office Assistant',
            'PROJECT OFFICER.xlsx': 'Project Officer',
            'RESEARCH OFFICER.xlsx': 'Research Officer',
        }

        # Ensure job roles exist
        for role_name in set(role_map.values()):
            JobRole.objects.get_or_create(name=role_name, defaults={'code': role_name.upper().replace(' ', '_')})

        templates_created = 0
        templates_updated = 0

        for workbook_data in data:
            filename = workbook_data.get('filename', '')
            role_name = role_map.get(filename, filename.replace('.xlsx', ''))

            self.stdout.write(f'\nProcessing: {filename} -> {role_name}')

            # Get or create the job role
            job_role = JobRole.objects.get(name=role_name)

            # Get or create the template
            template, created = AppraisalTemplate.objects.get_or_create(
                name=role_name,
                defaults={
                    'description': f'Appraisal template for {role_name}',
                    'job_role': job_role,
                }
            )

            if created:
                templates_created += 1
                self.stdout.write(self.style.SUCCESS(f'Created template: {template.name}'))
            else:
                templates_updated += 1
                self.stdout.write(f'Updated template: {template.name}')

            # Create a new template version
            version_number = '1.0'
            existing_versions = TemplateVersion.objects.filter(template=template).count()
            if existing_versions > 0:
                version_number = f'{existing_versions + 1}.0'

            # Prepare configuration snapshot
            config_snapshot = {
                'filename': filename,
                'sections': {}
            }

            # Create template version
            template_version = TemplateVersion.objects.create(
                template=template,
                version_number=version_number,
                effective_date='2026-01-01',
                change_description=f'Imported from {filename}',
                configuration_snapshot=config_snapshot,
                is_active=approve
            )

            if approve:
                template_version.approved_by = None  # Will be set by admin
                template_version.approval_date = None  # Will be set by admin

            # Process sections
            sections_data = workbook_data.get('sections', {})
            for section_code, section_data in sections_data.items():
                if section_code not in ['A', 'B', 'C']:
                    continue

                section_name = section_data.get('section_name', f'Section {section_code}')
                rating_range = section_data.get('rating_range', '0-5')
                total_weight = section_data.get('total_weight', 0)

                # Parse rating range
                rating_min, rating_max = self.parse_rating_range(rating_range)

                # Create section
                section = Section.objects.create(
                    template_version=template_version,
                    section_code=section_code,
                    section_name=section_name,
                    weight=total_weight,
                    rating_min=rating_min,
                    rating_max=rating_max,
                    order_index=ord(section_code) - ord('A')
                )

                config_snapshot['sections'][section_code] = {
                    'name': section_name,
                    'weight': float(total_weight),
                    'rating_range': rating_range
                }

                # Process subsections and indicators
                subsections = section_data.get('subsections', [])
                indicator_order = 0

                for subsection in subsections:
                    title = subsection.get('title', '')
                    indicators = subsection.get('indicators', [])

                    # If this is a header row (no indicators), skip
                    if not indicators:
                        continue

                    for indicator_data in indicators:
                        indicator_text = indicator_data.get('indicator', '')
                        weight = indicator_data.get('weight')

                        # Skip if no indicator text
                        if not indicator_text:
                            continue

                        # Create performance indicator
                        PerformanceIndicator.objects.create(
                            section=section,
                            indicator_text=indicator_text,
                            weight=weight,
                            order_index=indicator_order
                        )
                        indicator_order += 1

            # Create rating bands (based on documented bands)
            rating_bands = [
                (90, 100, 'Outstanding', 'Consistently exceeds expectations'),
                (80, 89, 'Very Good', 'Frequently exceeds expectations'),
                (70, 79, 'Good', 'Meets expected standards'),
                (60, 69, 'Needs Improvement', 'Partially meets expectations'),
                (0, 59, 'Unsatisfactory', 'Does not meet expectations'),
            ]

            for i, (min_score, max_score, classification, description) in enumerate(rating_bands):
                RatingBand.objects.create(
                    template_version=template_version,
                    min_score=min_score,
                    max_score=max_score,
                    classification=classification,
                    description=description,
                    order_index=i
                )

            # Update configuration snapshot
            template_version.configuration_snapshot = config_snapshot
            template_version.save()

        self.stdout.write(self.style.SUCCESS(f'\nImport complete!'))
        self.stdout.write(f'Templates created: {templates_created}')
        self.stdout.write(f'Templates updated: {templates_updated}')

    def parse_rating_range(self, range_str):
        """Parse rating range string like '0-5' or '0.0-1.0'"""
        try:
            parts = range_str.split('-')
            min_val = float(parts[0].strip())
            max_val = float(parts[1].strip())
            return min_val, max_val
        except (ValueError, IndexError):
            # Default to 0-5 if parsing fails
            return 0.0, 5.0
