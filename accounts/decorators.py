from django.http import HttpRequest, HttpResponseForbidden
from django.shortcuts import redirect
from functools import wraps


def redirect_autheticated_user(view_func):


    def wrapper(request: HttpRequest, *args, **kwargs):
        if request.user.is_authenticated:
            return redirect("home")
        
        return view_func(request, *args, **kwargs)
    
    return wrapper


def recruiter_required(view_func):
    """Decorator to restrict view access to recruiters only."""
    @wraps(view_func)
    def wrapper(request: HttpRequest, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect("login")
        
        if request.user.role != "recruiter":
            return HttpResponseForbidden("Only recruiters can access this page.")
        
        return view_func(request, *args, **kwargs)
    
    return wrapper


def job_seeker_required(view_func):
    """Decorator to restrict view access to job seekers only."""
    @wraps(view_func)
    def wrapper(request: HttpRequest, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect("login")
        
        if request.user.role != "job_seeker":
            return HttpResponseForbidden("Only job seekers can access this page.")
        
        return view_func(request, *args, **kwargs)
    
    return wrapper


def admin_required(view_func):
    """Decorator to restrict view access to admins only."""
    @wraps(view_func)
    def wrapper(request: HttpRequest, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect("login")
        
        if request.user.role != "admin":
            return HttpResponseForbidden("Only admins can access this page.")
        
        return view_func(request, *args, **kwargs)
    
    return wrapper