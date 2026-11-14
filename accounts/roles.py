"""Rôles et permissions de la plateforme.

- Rôle principal : champ `User.role` (user, student, customer, instructor, staff, admin, superadmin).
- Rôles supplémentaires : `User.extra_roles` (modèle `Role`), pour cumuler (ex. étudiant + client) ou créer
  de nouveaux rôles depuis l'administration, sans changer le code.
- « visitor » : toute personne non connectée.
- Chaque rôle a un groupe Django ; les permissions par défaut des rôles système sont dans DEFAULT_PERMISSIONS
  et sont synchronisées après chaque `migrate` (signal post_migrate).
"""
VISITOR = "visitor"
USER = "user"
STUDENT = "student"
CUSTOMER = "customer"
INSTRUCTOR = "instructor"
STAFF = "staff"
ADMIN = "admin"
SUPERADMIN = "superadmin"

SYSTEM_ROLES = {
    USER: ("Utilisateur", "Compte de base, sans achat."),
    STUDENT: ("Étudiant", "Suit des formations de Batch Academy."),
    CUSTOMER: ("Client", "A acheté un logiciel, un service, un agent IA ou un abonnement."),
    INSTRUCTOR: ("Professeur", "Crée et enseigne des formations."),
    STAFF: ("Équipe", "Support, devis, blog et documentation."),
    ADMIN: ("Administrateur", "Gère toute la plateforme."),
    SUPERADMIN: ("Super-administrateur", "Superutilisateur Django : tous les droits."),
}

# Rôles qui en incluent d'autres (un administrateur a aussi les droits de l'équipe, etc.).
IMPLIED = {
    SUPERADMIN: {ADMIN, STAFF, USER},
    ADMIN: {STAFF, USER},
    STAFF: {USER},
    INSTRUCTOR: {USER},
    CUSTOMER: {USER},
    STUDENT: {USER},
}

_PLATFORM_APPS = ("catalog", "agents", "automation", "billing", "solutions", "support", "content",
                  "courses", "learning", "marketplace", "notifications", "cohortes", "live", "pages")

# Permissions Django par défaut. "app.*" = toutes les permissions de l'application ; "app.view_*" = lecture seule.
DEFAULT_PERMISSIONS = {
    STAFF: ["support.*", "solutions.*", "content.*", "billing.view_*", "catalog.view_*", "agents.view_*",
            "automation.view_*", "accounts.view_user", "notifications.view_*", "pages.*"],
    ADMIN: [f"{app}.*" for app in _PLATFORM_APPS] + ["accounts.view_user", "accounts.change_user",
                                                     "accounts.view_role", "accounts.view_profile",
                                                     "core.view_auditlog"],
}


def user_roles(user):
    """Ensemble des rôles d'un utilisateur (rôle principal, rôles supplémentaires et rôles impliqués)."""
    if user is None or not getattr(user, "is_authenticated", False):
        return {VISITOR}
    roles = {user.role}
    if user.is_superuser:
        roles.add(SUPERADMIN)
    if user.pk:
        roles |= set(user.extra_roles.values_list("slug", flat=True))
    for role in list(roles):
        roles |= IMPLIED.get(role, set())
    return roles


def has_role(user, *slugs):
    """Vrai si l'utilisateur a au moins un des rôles demandés (le super-administrateur a tous les rôles)."""
    roles = user_roles(user)
    return SUPERADMIN in roles or any(slug in roles for slug in slugs)


def add_role(user, slug):
    """Ajoute un rôle supplémentaire (ex. « customer » au premier paiement). Sans effet s'il l'a déjà."""

    if slug == user.role:
        return False
    role = ensure_role(slug)
    if user.extra_roles.filter(pk=role.pk).exists():
        return False
    user.extra_roles.add(role)
    return True


def remove_role(user, slug):
    user.extra_roles.remove(*user.extra_roles.filter(slug=slug))


def ensure_role(slug):
    from .models import Role

    name, description = SYSTEM_ROLES.get(slug, (slug.capitalize(), ""))
    role, created = Role.objects.get_or_create(slug=slug, defaults={"name": name, "description": description,
                                                                    "is_system": slug in SYSTEM_ROLES})
    return role


def _matching_permissions(pattern):
    from django.contrib.auth.models import Permission

    app, _, codename = pattern.partition(".")
    qs = Permission.objects.filter(content_type__app_label=app)
    if codename == "*":
        return qs
    if codename.endswith("*"):
        return qs.filter(codename__startswith=codename[:-1])
    return qs.filter(codename=codename)


def sync_system_roles(**kwargs):
    """Crée les rôles système et donne à leurs groupes les permissions par défaut (idempotent)."""
    from django.db import DatabaseError

    try:
        for slug in SYSTEM_ROLES:
            role = ensure_role(slug)
            for pattern in DEFAULT_PERMISSIONS.get(slug, []):
                role.group.permissions.add(*_matching_permissions(pattern))
    except DatabaseError:  # tables pas encore créées (première migration partielle)
        pass


def sync_staff_groups(user):
    """Place un membre de l'équipe dans le groupe de son rôle principal (droits dans l'administration)."""
    if user.role not in (STAFF, ADMIN, SUPERADMIN):
        return
    role = ensure_role(user.role)
    if role.group_id:
        user.groups.add(role.group)
