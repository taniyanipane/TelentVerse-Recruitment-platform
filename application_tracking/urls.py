from django.urls import path
from . import views
from .views import list_adverts

urlpatterns = [
    path("create/",views.create_advert, name="create_advert"),
    path("search/",views.search, name="search"),
    path("my-applications/",views.my_applications, name="my_applications"),
    path("my-jobs/",views.my_jobs, name="my_jobs"),
    path("recruiter/dashboard/", views.recruiter_dashboard, name="recruiter_dashboard"),
    path("user/dashboard/", views.user_dashboard, name="user_dashboard"),
    path("user/profile/", views.user_profile, name="user_profile"),
    path("user/profile/upload-resume/", views.upload_resume, name="upload_resume"),
    path("user/profile/edit/", views.edit_profile, name="edit_profile"),
    path("admin/dashboard/", views.admin_dashboard, name="admin_dashboard"),
    path("admin/recruiters/", views.manage_recruiters, name="manage_recruiters"),
    path("admin/users/", views.manage_users, name="manage_users"),
    path("admin/user/<uuid:user_id>/delete/", views.delete_user, name="delete_user"),
    path("admin/user/<uuid:user_id>/toggle-status/", views.toggle_user_status, name="toggle_user_status"),
    path("admin/applications/", views.admin_all_applications, name="admin_applications"),
    path("admin/job/<uuid:advert_id>/delete/", views.admin_delete_job, name="admin_delete_job"),
    path("admin/job/<uuid:advert_id>/toggle-status/", views.admin_update_job_status, name="admin_toggle_job_status"),
    path("contact/", views.contact, name="contact"),
    path("application/<uuid:application_id>/",views.application_detail, name="application_detail"),
    path("application/<uuid:job_application_id>/decide/",views.decide, name="decide"),
    path("<uuid:advert_id>/",views.get_advert, name="job_advert"),
    path("<uuid:advert_id>/apply/",views.apply, name="apply_for_job"),
    path("<uuid:advert_id>/applications/",views.advert_applications, name="advert_applications"),
    path("<uuid:advert_id>/update/",views.update_advert, name="update_advert"),
    path("<uuid:advert_id>/delete/",views.delete_advert, name="delete_advert"),
    path("", list_adverts, name="home"),
    
]