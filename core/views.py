from django.shortcuts import render


def design_system(request):
    """Vitrine des composants du design system (page non indexée), avec de vrais objets quand ils existent."""
    from agents.models import AIAgent
    from automation.views import WORKFLOW_EXAMPLES
    from catalog.models import Product
    from courses.models import Course

    return render(request, "core/design_system.html", {
        "ds_colors": ["background", "foreground", "card", "secondary", "muted", "border", "primary", "accent"],
        "ds_product": Product.objects.public().first(),
        "ds_agent": AIAgent.objects.filter(status__in=["beta", "live"]).first(),
        "ds_course": Course.objects.filter(is_published=True).first(),
        "ds_workflow": WORKFLOW_EXAMPLES[0],
    })
