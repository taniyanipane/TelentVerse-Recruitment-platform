import os
import sys
import django

# Add the project root to the path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'talent_base.settings')
django.setup()

from accounts.models import User
from application_tracking.models import JobAdvert

# Get the recruiter account
recruiter = User.objects.filter(email='recruiter@example.com').first()
if not recruiter:
    print("Error: recruiter@example.com not found!")
    sys.exit(1)

print(f"Recruiter account: {recruiter.email} (ID: {recruiter.id})")

# Get all jobs
jobs = JobAdvert.objects.all()
print(f"Total jobs to update: {jobs.count()}")

# Update all jobs to be created by the recruiter
updated_count = JobAdvert.objects.filter(created_by__isnull=False).update(created_by=recruiter)
print(f"Updated {updated_count} jobs to be created by {recruiter.email}")

# Verify
print("\nVerification:")
for job in JobAdvert.objects.all()[:5]:
    print(f"  Job: {job.title} - Created by: {job.created_by.email if job.created_by else 'None'}")
