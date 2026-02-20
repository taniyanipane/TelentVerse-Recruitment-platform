from django.core.mail import EmailMultiAlternatives
from django.template.loader import get_template
from typing import List



def send_email(subject: str, email_to: List[str], html_template, context):
    msg = EmailMultiAlternatives(
        subject=subject, from_email="noreply@talentbase.com", to=email_to
    )
    html_template = get_template(html_template)
    html_alternative = html_template.render(context)
    msg.attach_alternative(html_alternative,"text/html")
    msg.send(fail_silently=False)
