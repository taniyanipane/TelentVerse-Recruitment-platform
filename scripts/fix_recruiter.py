import os
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'talent_base.settings')
import django
django.setup()

from accounts.models import User, UserRole

email = 'recruiter@example.com'
password = 'recruiter123'

u = User.objects.filter(email__iexact=email).first()
print('Before:', u, getattr(u, 'role', None), getattr(u, 'is_active', None), getattr(u, 'is_staff', None))

if not u:
    u = User.objects.create(email=email, role=UserRole.RECRUITER, is_active=True, is_staff=True)
    u.set_password(password)
    u.save()
    print('Created:', u.email)
else:
    u.role = UserRole.RECRUITER
    u.is_active = True
    u.is_staff = True
    u.set_password(password)
    u.save()
    print('Updated:', u.email)

print('Done.')
