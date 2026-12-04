from django.shortcuts import render, redirect
from django.contrib import messages
from django.conf import settings
from django.core.mail import send_mail
from django.urls import reverse_lazy
from django.views.generic import FormView, TemplateView

from .forms import ContactForm


def index(request):
    form = ContactForm()
    return render(request, "contactform/index.html", {"form": form})


class SuccessView(TemplateView):
    template_name = "success.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        # Check if the message exists and remove it immediately
        storage = messages.get_messages(self.request)
        has_lead = False
        for message in storage:
            if message.message == 'lead_generated':
                has_lead = True
                # Mark it as read/used by consuming it
                message.used = True

        context['just_submitted'] = has_lead
        context['form_location'] = self.request.session.pop('form_location', 'unknown')
        return context


class ContactView(FormView):
    form_class = ContactForm
    template_name = "contact.html"
    success_url = reverse_lazy("success")

    def form_valid(self, form):
        email = form.cleaned_data["email"]
        subject = form.cleaned_data["subject"]
        message = form.cleaned_data["message"]

        full_message = (
            f"Received message below from {email}, {subject}\n"
            f"________________________\n\n"
            f"{message}"
        )
        send_mail(
            subject="Received contact form submission",
            message=full_message,
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[settings.NOTIFY_EMAIL],
        )

        location = self.request.POST.get('form_location', 'unknown')
        self.request.session['form_location'] = location

        messages.success(self.request, 'lead_generated')
        return super().form_valid(form)
