from django.core.mail import EmailMultiAlternatives
from django.template.loader import render_to_string

from celery import shared_task


@shared_task 
def send_activation_email(email, activation_link):
    subject = "Activate your account"
    from_email = "youn6197@gmail.com"
    to = [email]
    html_content = render_to_string(
        "accounts/activation_email.html",
        {"activation_link": activation_link}
    )

    email_message = EmailMultiAlternatives(
        subject,
        "",
        from_email,
        to,
    )

    email_message.attach_alternative(html_content, "text/html")
    email_message.send()