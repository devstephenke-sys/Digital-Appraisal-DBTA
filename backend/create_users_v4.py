import os
import django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from django.contrib.auth.models import User
from users.models import Department, JobRole, UserProfile

def create_users():
    print("Creating comprehensive user structure...")
    
    # Get existing departments and job roles
    departments = {dept.code: dept for dept in Department.objects.all()}
    job_roles = {role.code: role for role in JobRole.objects.all()}
    
    print(f"Found {len(departments)} departments and {len(job_roles)} job roles")
    
    # Create Directors profile if not exists
    director = User.objects.get(username='director')
    if not hasattr(director, 'profile'):
        UserProfile.objects.get_or_create(
            user=director,
            defaults={
                'employee_id': 'DIR001',
                'department': departments.get('ELEARNING'),
                'job_role': job_roles.get('ELEARNING_OFFICER'),
                'employment_status': 'ACTIVE'
            }
        )
        print("Created Director profile")
    
    # Create or update Supervisors
    supervisors = {}
    supervisor_data = [
        ('supervisor1', 'Supervisor1@123', 'Jane', 'Smith', 'ELEARNING_OFFICER', 'ELEARNING'),
        ('supervisor2', 'Supervisor2@123', 'John', 'Doe', 'FINANCE_OFFICER', 'FIN'),
        ('supervisor3', 'Supervisor3@123', 'Mary', 'Johnson', 'PROJECT_OFFICER', 'OPS'),
    ]
    
    for username, password, first, last, role_code, dept_code in supervisor_data:
        user, created = User.objects.get_or_create(
            username=username,
            defaults={
                'email': f'{username}@dbta.local',
                'first_name': first,
                'last_name': last,
                'is_staff': True
            }
        )
        user.set_password(password)
        user.save()
        print(f"{'Created' if created else 'Updated'} Supervisor: {username}")
        
        # Get or create profile by employee_id
        UserProfile.objects.get_or_create(
            employee_id=f'SUP{username[-1]}',
            defaults={
                'user': user,
                'department': departments.get(dept_code),
                'job_role': job_roles.get(role_code),
                'employment_status': 'ACTIVE'
            }
        )
        
        supervisors[username] = user
    
    # Create or update Employees
    employee_data = [
        # E-Learning (2)
        ('elearning_assistant1', 'elearning_assistant1@123', 'James', 'Kamau', 'ASSISTANT_E-LEARNING', 'ELEARNING', 'supervisor1', 'EMP001'),
        ('elearning_officer1', 'elearning_officer1@123', 'Grace', 'Wanjiku', 'ELEARNING_OFFICER', 'ELEARNING', 'supervisor1', 'EMP002'),
        # IT Support (2)
        ('it_support1', 'it_support1@123', 'Peter', 'Ochieng', 'IT_SUPPORT', 'IT', 'supervisor1', 'EMP003'),
        ('it_support2', 'it_support2@123', 'Sarah', 'Mwangi', 'IT_SUPPORT', 'IT', 'supervisor1', 'EMP004'),
        # Finance (2)
        ('finance1', 'finance1@123', 'David', 'Njoroge', 'FINANCE_OFFICER', 'FIN', 'supervisor2', 'EMP005'),
        ('finance2', 'finance2@123', 'Lucy', 'Kamau', 'FINANCE_OFFICER', 'FIN', 'supervisor2', 'EMP006'),
        # Monitoring (2)
        ('monitoring1', 'monitoring1@123', 'Michael', 'Omondi', 'MONITORING_OFFICER', 'M&E', 'supervisor2', 'EMP007'),
        ('monitoring2', 'monitoring2@123', 'Hannah', 'Wairimu', 'MONITORING_OFFICER', 'M&E', 'supervisor2', 'EMP008'),
        # Operations - Project (2)
        ('project1', 'project1@123', 'Brian', 'Kipkorir', 'PROJECT_OFFICER', 'OPS', 'supervisor3', 'EMP009'),
        ('project2', 'project2@123', 'Esther', 'Chebet', 'PROJECT_OFFICER', 'OPS', 'supervisor3', 'EMP010'),
        # Operations - Office (2)
        ('office1', 'office1@123', 'Francis', 'Mutua', 'OFFICE_ASSISTANT', 'OPS', 'supervisor3', 'EMP011'),
        ('office2', 'office2@123', 'Mercy', 'Akinyi', 'OFFICE_ASSISTANT', 'OPS', 'supervisor3', 'EMP012'),
        # Operations - Driver (2)
        ('driver1', 'driver1@123', 'Joseph', 'Kiplagat', 'DRIVER_AND_LOGISTICS', 'OPS', 'supervisor3', 'EMP013'),
        ('driver2', 'driver2@123', 'Naomi', 'Jepchirchir', 'DRIVER_AND_LOGISTICS', 'OPS', 'supervisor3', 'EMP014'),
        # Communications (2)
        ('comm1', 'comm1@123', 'Anthony', 'Ndungu', 'COMMUNICATION_OFFICER', 'COMM', 'supervisor1', 'EMP015'),
        ('comm2', 'comm2@123', 'Patricia', 'Wanjiru', 'COMMUNICATION_OFFICER', 'COMM', 'supervisor1', 'EMP016'),
        # Research (2)
        ('research1', 'research1@123', 'Samuel', 'Koech', 'RESEARCH_OFFICER', 'R&D', 'supervisor3', 'EMP017'),
        ('research2', 'research2@123', 'Ruth', 'Mumo', 'RESEARCH_OFFICER', 'R&D', 'supervisor3', 'EMP018'),
    ]
    
    employees = []
    for username, password, first, last, role_code, dept_code, sup_username, emp_id in employee_data:
        user, created = User.objects.get_or_create(
            username=username,
            defaults={
                'email': f'{username}@dbta.local',
                'first_name': first,
                'last_name': last,
            }
        )
        user.set_password(password)
        user.save()
        print(f"{'Created' if created else 'Updated'} employee: {username}")
        
        # Get or create profile by employee_id
        profile, created = UserProfile.objects.get_or_create(
            employee_id=emp_id,
            defaults={
                'user': user,
                'department': departments.get(dept_code),
                'job_role': job_roles.get(role_code),
                'supervisor': supervisors.get(sup_username),
                'employment_status': 'ACTIVE'
            }
        )
        
        # Update existing profile if it was already there (with different user)
        if not created and profile.user != user:
            profile.user = user
            profile.supervisor = supervisors.get(sup_username)
            profile.save()
        elif not created:
            # Just update supervisor if user matches
            profile.supervisor = supervisors.get(sup_username)
            profile.save()
        
        employees.append(user)
    
    print(f"\nTotal: 1 Director, {len(supervisors)} Supervisors, {len(employees)} Employees")
    print("\nAll users created/updated successfully!")
    print("\nLogin credentials:")
    print("Director: director / Director@123")
    print("Supervisors: supervisor1-3 / Supervisor1-3@123")
    print("Employees: See USER_CREDENTIALS.md for full list")

if __name__ == '__main__':
    create_users()
