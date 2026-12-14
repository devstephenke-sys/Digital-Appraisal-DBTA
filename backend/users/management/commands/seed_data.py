from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from users.models import Department, JobRole, UserProfile, SupervisorAssignment
from appraisals.models import AppraisalCycle, Appraisal, TemplateVersion
from templates.models import AppraisalTemplate
from datetime import date, timedelta


class Command(BaseCommand):
    help = 'Seed development data for testing'

    def handle(self, *args, **options):
        self.stdout.write('Seeding development data...')
        
        # Create departments
        departments = [
            {'name': 'IT', 'code': 'IT'},
            {'name': 'Finance', 'code': 'FIN'},
            {'name': 'Human Resources', 'code': 'HR'},
            {'name': 'Operations', 'code': 'OPS'},
        ]
        
        for dept_data in departments:
            dept, created = Department.objects.get_or_create(
                code=dept_data['code'],
                defaults={'name': dept_data['name']}
            )
            if created:
                self.stdout.write(f'Created department: {dept.name}')
        
        # Create job roles (only if they don't exist from template import)
        roles = [
            {'name': 'Director', 'code': 'DIR'},
            {'name': 'IT Support Officer', 'code': 'IT_SUP'},
            {'name': 'Finance Officer', 'code': 'FIN_OFF'},
            {'name': 'Project Officer', 'code': 'PROJ_OFF'},
            {'name': 'Monitoring Officer', 'code': 'MON_OFF'},
        ]
        
        for role_data in roles:
            role, created = JobRole.objects.get_or_create(
                name=role_data['name'],
                defaults={'code': role_data['code']}
            )
            if created:
                self.stdout.write(f'Created job role: {role.name}')
        
        # Get or create the Director user
        director_user, created = User.objects.get_or_create(
            username='director',
            defaults={
                'email': 'director@dbta.local',
                'first_name': 'Director',
                'last_name': 'Director',
                'is_superuser': True,
                'is_staff': True
            }
        )
        if created:
            director_user.set_password('Director@123')
            director_user.save()
            self.stdout.write('Created director user (password: Director@123)')
        
        # Create Director profile
        director_role = JobRole.objects.get(name='Director')
        UserProfile.objects.get_or_create(
            user=director_user,
            defaults={
                'employee_id': 'DIR001',
                'department': Department.objects.get(code='IT'),
                'job_role': director_role,
                'employment_status': 'ACTIVE'
            }
        )
        
        # Create supervisor user
        supervisor_user, created = User.objects.get_or_create(
            username='supervisor',
            defaults={
                'email': 'supervisor@dbta.local',
                'first_name': 'Jane',
                'last_name': 'Smith',
                'is_staff': True
            }
        )
        if created:
            supervisor_user.set_password('Supervisor@123')
            supervisor_user.save()
            self.stdout.write('Created supervisor user (password: Supervisor@123)')
        
        # Create Supervisor profile
        supervisor_role = JobRole.objects.get(name='IT Support Officer')
        UserProfile.objects.get_or_create(
            user=supervisor_user,
            defaults={
                'employee_id': 'SUP001',
                'department': Department.objects.get(code='IT'),
                'job_role': supervisor_role,
                'employment_status': 'ACTIVE'
            }
        )
        
        # Create employee users
        employees = [
            {'username': 'employee1', 'first_name': 'John', 'last_name': 'Doe', 'role': 'IT Support Officer'},
            {'username': 'employee2', 'first_name': 'Alice', 'last_name': 'Johnson', 'role': 'Finance Officer'},
            {'username': 'employee3', 'first_name': 'Bob', 'last_name': 'Williams', 'role': 'Project Officer'},
        ]
        
        for emp_data in employees:
            user, created = User.objects.get_or_create(
                username=emp_data['username'],
                defaults={
                    'email': f"{emp_data['username']}@dbta.local",
                    'first_name': emp_data['first_name'],
                    'last_name': emp_data['last_name']
                }
            )
            if created:
                user.set_password('Employee@123')
                user.save()
                self.stdout.write(f'Created employee user: {user.username} (password: Employee@123)')
            
            # Create profile
            role = JobRole.objects.get(name=emp_data['role'])
            dept = Department.objects.get(code='IT' if emp_data['role'] == 'IT Support Officer' else 'FIN' if emp_data['role'] == 'Finance Officer' else 'OPS')
            
            UserProfile.objects.get_or_create(
                user=user,
                defaults={
                    'employee_id': f'EMP{user.id:03d}',
                    'department': dept,
                    'job_role': role,
                    'supervisor': supervisor_user,
                    'employment_status': 'ACTIVE'
                }
            )
        
        # Create supervisor assignments
        for emp in employees:
            emp_user = User.objects.get(username=emp['username'])
            SupervisorAssignment.objects.get_or_create(
                supervisor=supervisor_user,
                employee=emp_user,
                defaults={
                    'effective_date': date.today(),
                    'is_primary': True
                }
            )
        
        # Create appraisal cycle
        cycle, created = AppraisalCycle.objects.get_or_create(
            name='2026 Annual Appraisal',
            defaults={
                'description': 'Annual performance appraisal for 2026',
                'start_date': date.today(),
                'end_date': date.today() + timedelta(days=90),
                'self_assessment_deadline': date.today() + timedelta(days=30),
                'supervisor_assessment_deadline': date.today() + timedelta(days=60),
                'approval_deadline': date.today() + timedelta(days=75),
                'is_active': True,
                'created_by': director_user
            }
        )
        if created:
            self.stdout.write(f'Created appraisal cycle: {cycle.name}')
        
        # Get an active template version
        template = AppraisalTemplate.objects.first()
        if template:
            template_version = template.versions.filter(is_active=True).first()
            if template_version:
                # Create appraisals for employees
                for emp in employees:
                    emp_user = User.objects.get(username=emp['username'])
                    Appraisal.objects.get_or_create(
                        employee=emp_user,
                        cycle=cycle,
                        defaults={
                            'supervisor': supervisor_user,
                            'template_version': template_version,
                            'status': 'NOT_STARTED'
                        }
                    )
                self.stdout.write('Created appraisals for employees')
        
        self.stdout.write(self.style.SUCCESS('Development data seeded successfully!'))
        self.stdout.write('\nLogin credentials:')
        self.stdout.write('  Director: director / Director@123')
        self.stdout.write('  Supervisor: supervisor / Supervisor@123')
        self.stdout.write('  Employees: employee1, employee2, employee3 / Employee@123')
