from django.contrib import messages
from django.contrib.auth import get_user_model
from django.contrib.auth.decorators import login_required
from django.http import Http404
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from courses.models import Course

from . import services
from .models import Conversation


@login_required
def inbox(request):
    convs = list(services.conversations_for(request.user))
    for c in convs:
        c.other_user = c.other(request.user)
        c.unread = c.unread_for(request.user)
        c.last = c.messages.last()
    return render(request, "chat/inbox.html", {"conversations": convs})


@login_required
@require_POST
def start(request, course_id):
    """Ouvre (ou retrouve) le fil : l'étudiant écrit à son professeur, le professeur à `student`."""
    course = get_object_or_404(Course, pk=course_id)
    other = None
    if request.POST.get("student"):
        other = get_object_or_404(get_user_model(), pk=request.POST["student"])
    try:
        conv = services.open_conversation(request.user, course, other)
    except services.ChatError as exc:
        messages.error(request, str(exc))
        return redirect("learning:my_courses")
    return redirect("chat:thread", pk=conv.pk)


@login_required
def thread(request, pk):
    conv = get_object_or_404(Conversation.objects.select_related("course", "student", "teacher"), pk=pk)
    if not conv.is_member(request.user):
        raise Http404
    if request.method == "POST":
        try:
            services.send(conv, request.user, request.POST.get("body"))
        except services.ChatError as exc:
            messages.error(request, str(exc))
        return redirect("chat:thread", pk=pk)
    services.mark_read(conv, request.user)
    return render(request, "chat/thread.html", {
        "conv": conv, "other": conv.other(request.user), "items": conv.messages.select_related("sender"),
        "open": services.can_chat(conv.student, conv.teacher, conv.course),
    })
