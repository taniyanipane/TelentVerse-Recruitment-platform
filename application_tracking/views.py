from django.shortcuts import render,redirect,get_object_or_404
from .forms import JobAdvertForm,JobApplicationForm,JobApplication
from django.contrib.auth.models import User
from common.tasks import send_email 
from django.http import HttpRequest
from django.contrib.auth.decorators import login_required
from .models import JobAdvert
from .models import JobApplication
from django.contrib import messages
from django.utils import timezone
from django.core.paginator import Paginator
from django.http import HttpResponseForbidden
from application_tracking.models import ApplicationStatus
from django.db.models import Q
from accounts.decorators import recruiter_required, job_seeker_required, admin_required
from accounts.models import User as CustomUser


@login_required
def create_advert(request: HttpRequest):

    form = JobAdvertForm(request.POST or None)

    if form.is_valid():
        instance: JobAdvert = form.save(commit=False)
        instance.created_by = request.user
        instance.save()

        messages.success(request,"Advert created. you  can now receive application.")
        return redirect(instance.get_absolute_url())

    context = {
        "job_advert_form": form,
        "title": "Create a new advert",
        "btn_text": "Create advert"
    }    
    
    return render(request,"create_advert.html", context) 


def list_adverts(request: HttpRequest):
    active_jobs = JobAdvert.objects.active()

    paginator = Paginator(active_jobs,10)
    requested_page = request.GET.get("page")
    paginated_adverts = paginator.get_page(requested_page)
    print(paginated_adverts.next_page_number,paginated_adverts.previous_page_number,paginated_adverts.has_next)
    context = {
        "job_adverts": paginated_adverts
    }
    return render(request, "home.html", context)


def get_advert(request: HttpRequest,advert_id):
    form = JobApplicationForm()

    job_advert = get_object_or_404(JobAdvert, pk=advert_id)
    context = {
        "job_advert": job_advert,
        "application_form": form,
    }
    return render(request, "advert.html", context)
    ...

@login_required
def update_advert(request: HttpRequest, advert_id):
    advert: JobAdvert = get_object_or_404(JobAdvert, pk=advert_id)
    if request.user != advert.created_by:
        return HttpResponseForbidden("you can only update an advert created by you.")
    
    form = JobAdvertForm(request.POST or None, instance=advert)
    if form.is_valid():
        instance: JobAdvert = form.save(commit=False)
        instance.save()
        messages.success(request,"Advert updated successfully.")
        return redirect(instance.get_absolute_url())
    
    context = {
        "job_advert_form": form,
        "btn_text": "Update advert"
    }
    return render(request,"create_advert.html", context)

@login_required
def delete_advert(request: HttpRequest, advert_id):
    advert: JobAdvert = get_object_or_404(JobAdvert, pk=advert_id)
    if request.user != advert.created_by:
        return HttpResponseForbidden("you can only update an advert created by you.")
    
    advert.delete()
    messages.success(request,"Advert deleted successfully.")
    return redirect("my_jobs")


def apply(request: HttpRequest,advert_id):
    advert = get_object_or_404(JobAdvert, pk=advert_id)
    
    # Pre-fill form with logged-in user's data
    initial_data = {}
    if request.user.is_authenticated:
        try:
            initial_data['name'] = request.user.get_full_name() if hasattr(request.user, 'get_full_name') else str(request.user)
        except:
            initial_data['name'] = request.user.email.split('@')[0]
        initial_data['email'] = request.user.email
    
    if request.method == "POST":
        form = JobApplicationForm(request.POST, request.FILES)
        if form.is_valid():
            email=form.cleaned_data["email"]
            if advert.applications.filter(email__iexact=email).exists():
                messages.error(request,"you have already applied for this position")
                return redirect("job_advert", advert_id = advert_id)
            
            # To save the Job Applications.
            application: JobApplication = form.save(commit= False)
            application.job_advert = advert
            application.save()
            messages.success(request,"Application submitted successfully.")
            return redirect("job_advert",advert_id=advert_id)
        ...    
    else:
        form = JobApplicationForm(initial=initial_data)

    context = {
        "job_advert": advert,
        "application_form": form
    }    
    return render(request,"advert.html", context)

@login_required
def my_applications(request: HttpRequest):
    user: User = request.user
    applications = JobApplication.objects.filter(email=user.email)
    paginator = Paginator(applications,10)

    requested_page = request.GET.get("page")
    paginated_applications = paginator.get_page(requested_page)

    context = {
        "my_applications": paginated_applications
    }
    return render(request,"my_applications.html", context)
    
    
@login_required
def my_jobs(request: HttpRequest):
    user: User = request.user
    jobs = JobAdvert.objects.filter(created_by = user)
    paginator = Paginator(jobs,10)
    requested_page = request.GET.get("page")
    paginated_jobs = paginator.get_page(requested_page)

    context = {
        "my_jobs": paginated_jobs,
        "current_date": timezone.now().date()
    }

    return render(request,"my_jobs.html", context)

@login_required
def advert_applications(request: HttpRequest, advert_id):
    advert: JobAdvert = get_object_or_404(JobAdvert, pk=advert_id)
    if request.user != advert.created_by:
        return HttpResponseForbidden("You can only see applications for an advert created by you.")
    
    applications = advert.applications.all()
    #applications = JobApplication.objects.filter(job_advert= advert.id)
    paginator = Paginator(applications, 10)
    requested_page = request. GET. get("page")
    paginator_applications = paginator.get_page(requested_page)

    context = {
        "applications": paginator_applications,
        "advert": advert,
    }
    return render(request, "advert_applications.html", context)

@login_required
def decide(request: HttpRequest, job_application_id):
    job_application: JobApplication = get_object_or_404(JobApplication, pk=job_application_id)

    if request.user != job_application.job_advert.created_by:
        return HttpResponseForbidden("You can only decide on an advert created by you.")
    
    if request.method == "POST":
        status = request.POST.get("status")
        job_application.status = status
        job_application.save(update_fields=["status"])
        messages.success(request, f"Application status updated to {status}")

        if status == ApplicationStatus.REJECTED:
            context = {
                "applicant_name": job_application.name,
                "job_title":job_application.job_advert.title,
                "company_name":job_application.job_advert.company_name,
            }
            send_email(
                f"Application Outcome for {job_application.job_advert.title}",
                [job_application.email],
                "emails/job_application_update.html",
                context
            )

        return redirect("advert_applications",advert_id=job_application.job_advert.id)     
    
def search(request: HttpRequest):
    keyword = request.GET.get("keyword")
    location = request.GET.get("location")

    query = Q()


    result = JobAdvert.objects.search(keyword, location)
    paginator = Paginator(result,10)
    requested_page = request.GET.get("page")
    paginated_adverts = paginator.get_page(requested_page)

    context = {
        "job_adverts": paginated_adverts
    }     

    return render(request, "home.html", context)          

@login_required
def application_detail(request: HttpRequest, application_id):
    """View to display detailed information about a specific application"""
    application = get_object_or_404(JobApplication, pk=application_id)
    
    # Ensure user can only view their own applications
    if application.email != request.user.email:
        messages.error(request, "You don't have permission to view this application.")
        return redirect("my_applications")
    
    context = {
        "application": application
    }
    return render(request, "application_detail.html", context)

@recruiter_required
def recruiter_dashboard(request: HttpRequest):
    """Dashboard for recruiters showing overview of job postings and applications."""
    user = request.user
    jobs = JobAdvert.objects.filter(created_by=user)
    applications = JobApplication.objects.filter(job_advert__created_by=user)
    
    context = {
        "total_jobs": jobs.count(),
        "active_jobs": jobs.filter(is_published=True).count(),
        "total_applications": applications.count(),
        "pending_applications": applications.filter(status=ApplicationStatus.APPLIED).count(),
        "jobs": jobs.order_by("-created_at")[:10],
        "recent_applications": applications.order_by("-created_at")[:10],
        "current_date": timezone.now().date(),
    }

    return render(request, "recruiter_dashboard.html", context)


@job_seeker_required
def user_dashboard(request: HttpRequest):
    """Dashboard for job seekers showing their applications and saved jobs."""
    user = request.user
    applications = JobApplication.objects.filter(email=user.email).select_related('job_advert').order_by("-created_at")
    jobs = JobAdvert.objects.active().order_by("-created_at")
    
    # Handle search and filter functionality
    search_query = request.GET.get('search', '')
    status_filter = request.GET.get('status', '')
    
    if search_query:
        applications = applications.filter(
            Q(job_advert__title__icontains=search_query) |
            Q(job_advert__company_name__icontains=search_query) |
            Q(name__icontains=search_query)
        )
    
    if status_filter:
        applications = applications.filter(status=status_filter)
    
    paginator = Paginator(applications, 10)
    requested_page = request.GET.get("page")
    paginated_applications = paginator.get_page(requested_page)

    # Count applications by status (based on filtered results)
    interview_count = applications.filter(status=ApplicationStatus.INTERVIEW).count()
    rejected_count = applications.filter(status=ApplicationStatus.REJECTED).count()

    context = {
        "total_applications": applications.count(),
        "interview_count": interview_count,
        "rejected_count": rejected_count,
        "my_applications": paginated_applications,
        "jobs": jobs,
    }

    return render(request, "user_dashboard.html", context)


@job_seeker_required
def user_profile(request: HttpRequest):
    """User profile page showing user details and statistics."""
    user = request.user
    applications = JobApplication.objects.filter(email=user.email)
    
    context = {
        "user": user,
        "total_applications": applications.count(),
        "interview_count": applications.filter(status=ApplicationStatus.INTERVIEW).count(),
        "rejected_count": applications.filter(status=ApplicationStatus.REJECTED).count(),
        "pending_count": applications.filter(status=ApplicationStatus.APPLIED).count(),
    }

    return render(request, "user_profile.html", context)


@job_seeker_required
def upload_resume(request: HttpRequest):
    """Upload resume for the user."""
    user = request.user
    
    if request.method == 'POST':
        resume_file = request.FILES.get('resume')
        if resume_file:
            user.resume = resume_file
            user.save()
            messages.success(request, "Resume uploaded successfully!")
        else:
            messages.error(request, "Please select a file to upload.")
    
    return redirect('user_profile')


@login_required
def edit_profile(request: HttpRequest):
    """Edit user profile page."""
    user = request.user
    
    if request.method == 'POST':
        # Handle form submission
        first_name = request.POST.get('first_name', '')
        last_name = request.POST.get('last_name', '')
        
        user.first_name = first_name
        user.last_name = last_name
        user.save()
        
        messages.success(request, "Profile updated successfully!")
        return redirect('user_profile')
    
    context = {
        "user": user,
    }

    return render(request, "edit_profile.html", context)


def contact(request: HttpRequest):
    """Contact page view."""
    if request.method == 'POST':
        name = request.POST.get('name', '')
        email = request.POST.get('email', '')
        subject = request.POST.get('subject', '')
        message = request.POST.get('message', '')
        
        # Here you would typically send an email or save to database
        # For now, we'll just show a success message
        messages.success(request, "Thank you for your message! We'll get back to you soon.")
        return redirect('contact')
    
    return render(request, "contact.html")


@admin_required
def admin_dashboard(request: HttpRequest):
    """Admin dashboard showing overview of all users, jobs, and applications."""
    # Get statistics
    total_recruiters = CustomUser.objects.filter(role="recruiter").count()
    total_job_seekers = CustomUser.objects.filter(role="job_seeker").count()
    total_users = CustomUser.objects.count()
    
    total_jobs = JobAdvert.objects.count()
    active_jobs = JobAdvert.objects.active().count()
    
    total_applications = JobApplication.objects.count()
    pending_applications = JobApplication.objects.filter(status=ApplicationStatus.APPLIED).count()
    
    # Get recent users
    recent_users = CustomUser.objects.order_by("-created_at")[:10]
    
    # Get recent jobs
    recent_jobs = JobAdvert.objects.order_by("-created_at")[:10]
    
    context = {
        "total_users": total_users,
        "total_recruiters": total_recruiters,
        "total_job_seekers": total_job_seekers,
        "total_jobs": total_jobs,
        "active_jobs": active_jobs,
        "total_applications": total_applications,
        "pending_applications": pending_applications,
        "recent_users": recent_users,
        "recent_jobs": recent_jobs,
    }
    
    return render(request, "admin_dashboard.html", context)


@admin_required
def manage_recruiters(request: HttpRequest):
    """Admin page to manage recruiters."""
    recruiters = CustomUser.objects.filter(role="recruiter").order_by("-created_at")
    
    paginator = Paginator(recruiters, 20)
    requested_page = request.GET.get("page")
    paginated_recruiters = paginator.get_page(requested_page)
    
    context = {
        "recruiters": paginated_recruiters,
    }
    
    return render(request, "manage_recruiters.html", context)


@admin_required
def manage_users(request: HttpRequest):
    """Admin page to manage all users."""
    users = CustomUser.objects.all().order_by("-created_at")
    
    paginator = Paginator(users, 20)
    requested_page = request.GET.get("page")
    paginated_users = paginator.get_page(requested_page)
    
    context = {
        "users": paginated_users,
    }
    
    return render(request, "manage_users.html", context)


@admin_required
def delete_user(request: HttpRequest, user_id):
    """Admin view to delete a user."""
    user = get_object_or_404(CustomUser, pk=user_id)
    
    # Prevent admin from deleting themselves
    if user == request.user:
        messages.error(request, "You cannot delete your own account.")
        return redirect("manage_users")
    
    user.delete()
    messages.success(request, f"User {user.email} has been deleted successfully.")
    
    # Redirect to appropriate page based on user role
    if user.role == "recruiter":
        return redirect("manage_recruiters")
    return redirect("manage_users")


@admin_required
def toggle_user_status(request: HttpRequest, user_id):
    """Admin view to activate/deactivate a user."""
    user = get_object_or_404(CustomUser, pk=user_id)
    
    # Prevent admin from deactivating themselves
    if user == request.user:
        messages.error(request, "You cannot deactivate your own account.")
        return redirect("manage_users")
    
    user.is_active = not user.is_active
    user.save()
    
    status = "activated" if user.is_active else "deactivated"
    messages.success(request, f"User {user.email} has been {status}.")
    
    # Redirect to appropriate page based on user role
    if user.role == "recruiter":
        return redirect("manage_recruiters")
    return redirect("manage_users")


@admin_required
def admin_all_applications(request: HttpRequest):
    """Admin view to see all applications across all jobs."""
    applications = JobApplication.objects.all().select_related('job_advert').order_by("-created_at")
    
    # Handle search and filter
    search_query = request.GET.get('search', '')
    status_filter = request.GET.get('status', '')
    
    if search_query:
        applications = applications.filter(
            Q(email__icontains=search_query) |
            Q(name__icontains=search_query) |
            Q(job_advert__title__icontains=search_query)
        )
    
    if status_filter:
        applications = applications.filter(status=status_filter)
    
    paginator = Paginator(applications, 20)
    requested_page = request.GET.get("page")
    paginated_applications = paginator.get_page(requested_page)
    
    context = {
        "applications": paginated_applications,
        "status_choices": ApplicationStatus.choices,
    }
    
    return render(request, "admin_applications.html", context)


@admin_required
def admin_delete_job(request: HttpRequest, advert_id):
    """Admin view to delete any job post."""
    job = get_object_or_404(JobAdvert, pk=advert_id)
    
    job_title = job.title
    job.delete()
    
    messages.success(request, f"Job '{job_title}' has been deleted successfully.")
    return redirect("admin_dashboard")


@admin_required
def admin_update_job_status(request: HttpRequest, advert_id):
    """Admin view to toggle job publish status."""
    job = get_object_or_404(JobAdvert, pk=advert_id)
    
    job.is_published = not job.is_published
    job.save()
    
    status = "published" if job.is_published else "unpublished"
    messages.success(request, f"Job '{job.title}' has been {status}.")
    return redirect("admin_dashboard") 