from django.shortcuts import render, redirect
from django.http import HttpRequest, HttpResponseRedirect
from django.urls import reverse
from .models import User, PendingUser,Token,TokenType
from django.contrib import messages, auth
from django.contrib.auth.hashers import make_password
from django.utils.crypto import get_random_string
from datetime import datetime, timezone
from common.tasks import send_email
from django.contrib.auth import get_user_model
from .decorators import redirect_autheticated_user 


# Create your views here.

def home(request: HttpRequest):
    return render(request,"home.html")


# login view
@redirect_autheticated_user 
def login(request:HttpRequest):
    if request.method == "POST":
        email:str = request.POST.get("email")
        password:str = request.POST.get("password")

        user = auth.authenticate(request,email=email, password=password)

        if user is not None:
            auth.login(request,user)
            messages.success(request, "You are now logged in")
            # Redirect based on user role
            if user.role == "admin":
                return redirect("admin_dashboard")
            elif user.role == "recruiter":
                return redirect("recruiter_dashboard")
            else:
                return redirect("user_dashboard")  
        else:
            messages.error(request, "Invalid credentials")
            return redirect("login")     

    else:
        return render(request,"login.html")    
    
# logout views.

def logout(request: HttpRequest):
    auth.logout(request)
    messages.success(request,"you are now logged out.")
    return redirect("home")

@redirect_autheticated_user 
def register(request: HttpRequest):
    if request.method == "POST":
        email : str = request.POST["email"]
        password : str = request.POST["password"]
        cleaned_email = email.lower()


        if User.objects.filter(email=cleaned_email).exists():
            messages.error(request,"Email exists on the platform")
            return HttpResponseRedirect(f"{reverse('login')}?show=register")
        
        else:
            verification_code = get_random_string(10)
            PendingUser.objects.update_or_create(
                email=cleaned_email,
                defaults={
                    "password": make_password(password),
                    "verification_code": verification_code,
                    "created_at": datetime.now(timezone.utc)

                }
            )
            send_email(
                "Verify Your Account",
                [cleaned_email],
                "emails/email_verification_template.html",
                context= {"code": verification_code}
            )
            messages.success(request, f"Verification code sent to {cleaned_email}")
            return render(request,"verify_account.html", context={"email":cleaned_email})
    else:
        # Redirect to login page where registration form is available as a tab
        return redirect("login")


def verify_account(request: HttpRequest):
    if request.method == "POST":
        code: str = request.POST["code"]
        email: str = request.POST["email"]
        pending_user: PendingUser = PendingUser.objects.filter(
            verification_code = code,email = email
        ).first()
        if pending_user and pending_user.is_valid():
            user = User.objects.create(
                email = pending_user.email, password=pending_user.password
            )
            pending_user.delete()
            auth.login(request,user)
            messages.success(request,"Account verified. you are now logged in ")
            return redirect("home")
        else:
            messages.error(request,"Invalid or expired verification code")
            return render(request,"verify_account.html",{"email":email} , status=400)
    else:
        # GET request - display the verification form
        email = request.GET.get("email", "")
        return render(request, "verify_account.html", {"email": email}) 


def send_password_reset_link(request: HttpRequest):
    if request.method == "POST":
        email:str = request.POST.get("email")
        user = get_user_model().objects.filter(email=email.lower()).first()

        if user:
            token, _ = Token.objects.update_or_create(
                user=user,
                token_type=TokenType.PASSWORD_RESET,
                defaults={
                    "token": get_random_string(20),
                    "created_at": datetime.now(timezone.utc)
                    }
                )
            email_data = {
                "email": email.lower(),
                "token": token.token
            }
            send_email(
                "Your Password Reset Link",
                [email],
                "emails/password_reset_template.html",
                email_data 
            )
            messages.success(request,"Reset link sent to your email")
            reset_link = f"http://127.0.0.1:8000/auth/verify-password-reset-link?email={email.lower()}&token={token.token}"
            
            # Print clean link for development
            print("\n" + "="*60)
            print("[LINK] PASSWORD RESET LINK (DEV MODE ONLY):")
            print(reset_link)
            print("="*60 + "\n")
            
            return render(request,"forgot_password.html", {"reset_link": reset_link, "email": email.lower()})

        else:
            messages.error(request,"Email not found")
            return redirect("reset_password_via_email")    

    else:
        return render(request,"forgot_password.html")   


def verify_password_reset_link(request: HttpRequest):
    email = request.GET.get("email") 
    reset_token = request.GET.get("token")

    token: Token = Token.objects.filter(
        user__email=email, token=reset_token,token_type = TokenType.PASSWORD_RESET
    ).first()

    if not token or not token.is_valid():
        messages.error(request,"Invalid or expired reset link.")
        return redirect("reset_password_via_email")               

    return render(request,"set_new_password_using_reset_token.html", context={"email":email,
                                                                              "token":reset_token})


def set_new_password_using_reset_link(request: HttpRequest):
    """Set a new password given the token sent to the user email"""

    if request.method == "POST":
        password1: str = request.POST.get("password1")
        password2: str = request.POST.get("password2")
        email: str = request.POST.get("email")
        reset_token = request.POST.get("token")


        if password1 != password2:
            messages.error(request,"Password do not match")
            return render(request,"set_new_password_using_reset_token.html",{"email":email, "token":reset_token})
        

        token: Token = Token.objects.filter(
            token=reset_token, token_type=TokenType.PASSWORD_RESET, user__email=email
        ).first()

        if not token or not token.is_valid():
            messages.error(request, "Expired or invalid reset link")
            return redirect("reset_password_via_email")

        
        token.reset_user_password(password1)
        token.delete()
        messages.success(request,"Password changed.")
        return redirect("login")


def social_auth(request: HttpRequest, provider: str):
    """Handle social authentication for Google and LinkedIn"""
    
    # For now, this is a placeholder that shows a message
    # In production, you would integrate with OAuth providers
    
    if provider == 'google':
        messages.info(request, "Google authentication is being set up. Please use email/password login for now.")
    elif provider == 'linkedin':
        messages.info(request, "LinkedIn authentication is being set up. Please use email/password login for now.")
    else:
        messages.error(request, "Invalid authentication provider.")
    
    return redirect("login")