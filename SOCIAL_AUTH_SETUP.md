# Social Authentication Setup Guide

This guide explains how to set up Google and LinkedIn OAuth authentication for the TalentVerse platform.

## Current Status

✅ **UI is Ready**: The login page now has active "Continue with Google" and "Continue with LinkedIn" buttons.

⚠️ **Backend Setup Required**: To make these buttons fully functional, you need to configure OAuth credentials from Google and LinkedIn.

## Prerequisites

- Google Cloud Console account
- LinkedIn Developer account
- Django project with social authentication support

---

## Option 1: Using Django-allauth (Recommended)

### Step 1: Install Required Packages

```bash
pip install django-allauth
```

### Step 2: Update settings.py

Add to `INSTALLED_APPS`:

```python
INSTALLED_APPS = [
    # ... existing apps
    'django.contrib.sites',
    'allauth',
    'allauth.account',
    'allauth.socialaccount',
    'allauth.socialaccount.providers.google',
    'allauth.socialaccount.providers.linkedin_oauth2',
]

# Add this
SITE_ID = 1

# Authentication backends
AUTHENTICATION_BACKENDS = [
    'django.contrib.auth.backends.ModelBackend',
    'allauth.account.auth_backends.AuthenticationBackend',
]

# Allauth settings
ACCOUNT_EMAIL_REQUIRED = True
ACCOUNT_USERNAME_REQUIRED = False
ACCOUNT_AUTHENTICATION_METHOD = 'email'
SOCIALACCOUNT_AUTO_SIGNUP = True
SOCIALACCOUNT_EMAIL_VERIFICATION = 'none'

# Redirect URLs
LOGIN_REDIRECT_URL = '/'
ACCOUNT_LOGOUT_REDIRECT_URL = '/'
```

### Step 3: Update urls.py

In `talent_base/urls.py`, add:

```python
from django.urls import path, include

urlpatterns = [
    # ... existing patterns
    path('accounts/', include('allauth.urls')),
]
```

### Step 4: Run Migrations

```bash
python manage.py migrate
```

### Step 5: Get Google OAuth Credentials

1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Create a new project or select existing one
3. Enable "Google+ API"
4. Go to "Credentials" → "Create Credentials" → "OAuth 2.0 Client ID"
5. Set Application type to "Web application"
6. Add Authorized redirect URIs:
   - `http://127.0.0.1:8000/accounts/google/login/callback/`
   - `http://localhost:8000/accounts/google/login/callback/`
7. Copy the Client ID and Client Secret

### Step 6: Get LinkedIn OAuth Credentials

1. Go to [LinkedIn Developers](https://www.linkedin.com/developers/)
2. Create a new app
3. In "Auth" tab, add Redirect URLs:
   - `http://127.0.0.1:8000/accounts/linkedin_oauth2/login/callback/`
   - `http://localhost:8000/accounts/linkedin_oauth2/login/callback/`
4. Copy the Client ID and Client Secret

### Step 7: Configure in Django Admin

1. Run the development server: `python manage.py runserver`
2. Go to `http://127.0.0.1:8000/admin/`
3. Navigate to "Sites" and update the domain to `127.0.0.1:8000`
4. Navigate to "Social applications" → "Add social application"

**For Google:**
- Provider: Google
- Name: Google OAuth
- Client id: [Your Google Client ID]
- Secret key: [Your Google Client Secret]
- Sites: Select your site

**For LinkedIn:**
- Provider: LinkedIn OAuth2
- Name: LinkedIn OAuth
- Client id: [Your LinkedIn Client ID]
- Secret key: [Your LinkedIn Client Secret]
- Sites: Select your site

### Step 8: Update Login Template

Replace the social auth URLs in `accounts/templates/login.html`:

```html
<a href="{% provider_login_url 'google' %}" class="login-social-btn google-btn">
    <!-- Google SVG -->
    Continue with Google
</a>

<a href="{% provider_login_url 'linkedin_oauth2' %}" class="login-social-btn linkedin-btn">
    <!-- LinkedIn SVG -->
    Continue with LinkedIn
</a>
```

Don't forget to add at the top of the template:
```html
{% load socialaccount %}
```

---

## Option 2: Using Python Social Auth

### Step 1: Install Package

```bash
pip install social-auth-app-django
```

### Step 2: Update settings.py

```python
INSTALLED_APPS = [
    # ... existing apps
    'social_django',
]

AUTHENTICATION_BACKENDS = [
    'social_core.backends.google.GoogleOAuth2',
    'social_core.backends.linkedin.LinkedinOAuth2',
    'django.contrib.auth.backends.ModelBackend',
]

# Social Auth Settings
SOCIAL_AUTH_GOOGLE_OAUTH2_KEY = 'your-google-client-id'
SOCIAL_AUTH_GOOGLE_OAUTH2_SECRET = 'your-google-client-secret'

SOCIAL_AUTH_LINKEDIN_OAUTH2_KEY = 'your-linkedin-client-id'
SOCIAL_AUTH_LINKEDIN_OAUTH2_SECRET = 'your-linkedin-client-secret'

SOCIAL_AUTH_LINKEDIN_OAUTH2_SCOPE = ['r_basicprofile', 'r_emailaddress']
SOCIAL_AUTH_LINKEDIN_OAUTH2_FIELD_SELECTORS = ['email-address', 'formatted-name', 'public-profile-url']

# Pipeline
SOCIAL_AUTH_PIPELINE = (
    'social_core.pipeline.social_auth.social_details',
    'social_core.pipeline.social_auth.social_uid',
    'social_core.pipeline.social_auth.auth_allowed',
    'social_core.pipeline.social_auth.social_user',
    'social_core.pipeline.user.get_username',
    'social_core.pipeline.user.create_user',
    'social_core.pipeline.social_auth.associate_user',
    'social_core.pipeline.social_auth.load_extra_data',
    'social_core.pipeline.user.user_details',
)
```

### Step 3: Update urls.py

```python
urlpatterns = [
    # ... existing patterns
    path('social-auth/', include('social_django.urls', namespace='social')),
]
```

### Step 4: Update Login Template

```html
<a href="{% url 'social:begin' 'google-oauth2' %}" class="login-social-btn google-btn">
    Continue with Google
</a>

<a href="{% url 'social:begin' 'linkedin-oauth2' %}" class="login-social-btn linkedin-btn">
    Continue with LinkedIn
</a>
```

---

## Environment Variables (Recommended for Production)

Create a `.env` file:

```env
GOOGLE_OAUTH_CLIENT_ID=your-google-client-id
GOOGLE_OAUTH_CLIENT_SECRET=your-google-client-secret

LINKEDIN_OAUTH_CLIENT_ID=your-linkedin-client-id
LINKEDIN_OAUTH_CLIENT_SECRET=your-linkedin-client-secret
```

Install python-decouple:
```bash
pip install python-decouple
```

Update settings.py:
```python
from decouple import config

SOCIAL_AUTH_GOOGLE_OAUTH2_KEY = config('GOOGLE_OAUTH_CLIENT_ID')
SOCIAL_AUTH_GOOGLE_OAUTH2_SECRET = config('GOOGLE_OAUTH_CLIENT_SECRET')

SOCIAL_AUTH_LINKEDIN_OAUTH2_KEY = config('LINKEDIN_OAUTH_CLIENT_ID')
SOCIAL_AUTH_LINKEDIN_OAUTH2_SECRET = config('LINKEDIN_OAUTH_CLIENT_SECRET')
```

---

## Testing

1. Start the development server: `python manage.py runserver`
2. Navigate to: `http://127.0.0.1:8000/auth/login/`
3. Click "Continue with Google" or "Continue with LinkedIn"
4. Complete the OAuth flow
5. You should be redirected back and logged in

---

## Troubleshooting

### Common Issues:

1. **Redirect URI mismatch**: Ensure the redirect URIs in Google/LinkedIn console match exactly with your Django URLs.

2. **Site domain not set**: Make sure the Site domain in Django admin matches your development domain.

3. **Missing scopes**: Ensure you've requested the necessary scopes (email, profile) in your OAuth app settings.

4. **HTTPS required in production**: OAuth providers require HTTPS in production. Use ngrok for local testing with HTTPS.

---

## Current Implementation

The buttons are currently active and will redirect to a placeholder view that shows an informational message. Once you complete the OAuth setup above, the buttons will work with real authentication.

The placeholder view in `accounts/views.py`:
```python
def social_auth(request: HttpRequest, provider: str):
    if provider == 'google':
        messages.info(request, "Google authentication is being set up...")
    elif provider == 'linkedin':
        messages.info(request, "LinkedIn authentication is being set up...")
    return redirect("login")
```

Replace this with the actual OAuth implementation once configured.

---

## Security Notes

- Never commit OAuth credentials to version control
- Use environment variables for sensitive data
- Enable HTTPS in production
- Regularly rotate OAuth secrets
- Implement rate limiting on authentication endpoints
- Monitor for suspicious authentication attempts

---

## Additional Resources

- [Django-allauth Documentation](https://django-allauth.readthedocs.io/)
- [Python Social Auth Documentation](https://python-social-auth.readthedocs.io/)
- [Google OAuth 2.0 Guide](https://developers.google.com/identity/protocols/oauth2)
- [LinkedIn OAuth 2.0 Guide](https://docs.microsoft.com/en-us/linkedin/shared/authentication/authentication)
