from django.shortcuts import render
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
        has_lead = False
        for message in messages.get_messages(self.request):
            if message.message == 'lead_generated':
                has_lead = True
            # Iterating messages already consumes them - no need for message.used = True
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

        ALLOWED_LOCATIONS = {'sidebar', 'contact-page'}
        raw_location = self.request.POST.get('form_location', '')
        location = raw_location if raw_location in ALLOWED_LOCATIONS else 'unknown'

        self.request.session['form_location'] = location
        messages.success(self.request, 'lead_generated')
        return super().form_valid(form)
