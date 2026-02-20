import os
import sys
import django

# Add the project root to the path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'talent_base.settings')
django.setup()

from accounts.models import User, PendingUser, Token
from application_tracking.models import JobAdvert, JobApplication

print('=' * 60)
print('USERS')
print('=' * 60)
users = User.objects.all()
print(f'Total: {users.count()}')
for u in users.values('id', 'email', 'role', 'is_active', 'is_staff', 'created_at'):
    print(u)

print()
print('=' * 60)
print('PENDING USERS')
print('=' * 60)
pending = PendingUser.objects.all()
print(f'Total: {pending.count()}')
for p in pending.values('id', 'email', 'verification_code', 'created_at'):
    print(p)

print()
print('=' * 60)
print('TOKENS')
print('=' * 60)
tokens = Token.objects.all()
print(f'Total: {tokens.count()}')
for t in tokens.values('id', 'user_id', 'token_type', 'created_at'):
    print(t)

print()
print('=' * 60)
print('JOB ADVERTS')
print('=' * 60)
adverts = JobAdvert.objects.all()
print(f'Total: {adverts.count()}')
for j in adverts.values('id', 'title', 'company_name', 'is_published', 'deadline', 'created_by_id', 'created_at'):
    print(j)

print()
print('=' * 60)
print('JOB APPLICATIONS')
print('=' * 60)
applications = JobApplication.objects.all()
print(f'Total: {applications.count()}')
for a in applications.values('id', 'name', 'email', 'status', 'job_advert_id', 'created_at'):
    print(a)
