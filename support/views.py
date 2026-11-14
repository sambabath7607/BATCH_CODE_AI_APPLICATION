from django import forms
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.http import Http404
from django.shortcuts import get_object_or_404, redirect, render
from django.utils.translation import gettext as _
from django.utils.translation import gettext_lazy
from django.views.decorators.http import require_POST

from . import services
from .models import SupportTicket


class TicketForm(forms.ModelForm):
    body = forms.CharField(label=gettext_lazy("Décrivez votre demande"), widget=forms.Textarea(attrs={"rows": 6, "maxlength": 10000}))

    class Meta:
        model = SupportTicket
        fields = ("subject", "category", "product")

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        from catalog.models import Product

        self.fields["product"].queryset = Product.objects.public()
        self.fields["product"].required = False


class ReplyForm(forms.Form):
    body = forms.CharField(label=gettext_lazy("Votre réponse"), widget=forms.Textarea(attrs={"rows": 4, "maxlength": 10000}))


def _ticket(request, pk):
    ticket = get_object_or_404(SupportTicket.objects.select_related("user", "product"), pk=pk)
    if ticket.user_id != request.user.pk and not request.user.has_role("staff"):
        raise Http404
    return ticket


@login_required
def ticket_list(request):
    tickets = SupportTicket.objects.filter(user=request.user)
    return render(request, "support/list.html", {"tickets": tickets, "section": "support"})


@login_required
def ticket_new(request):
    form = TicketForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        try:
            ticket = services.open_ticket(request.user, form.cleaned_data["subject"], form.cleaned_data["body"],
                                          form.cleaned_data["category"], form.cleaned_data.get("product"), request)
        except services.TicketLimitReached as exc:
            messages.error(request, str(exc))
        else:
            messages.success(request, _("Ticket envoyé. Nous vous répondons rapidement."))
            return redirect(ticket)
    return render(request, "support/new.html", {"form": form, "section": "support"})


@login_required
def ticket_detail(request, pk):
    ticket = _ticket(request, pk)
    form = ReplyForm(request.POST or None)
    if request.method == "POST" and ticket.status != SupportTicket.Status.CLOSED and form.is_valid():
        services.reply(ticket, request.user, form.cleaned_data["body"])
        return redirect(ticket)
    return render(request, "support/detail.html", {"ticket": ticket, "ticket_messages": ticket.messages.select_related("author"),
                                                   "form": form, "section": "support"})


@login_required
@require_POST
def ticket_close(request, pk):
    ticket = _ticket(request, pk)
    services.close(ticket, request.user)
    messages.success(request, _("Ticket fermé."))
    return redirect(ticket)
