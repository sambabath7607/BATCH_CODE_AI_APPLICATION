# Lot 4 (V1, V2) : le produit YouTube Uploader passe en « Bêta » (décision D11 : jusqu'à la vérification Google)
# et reçoit le texte du nouveau parcours (sans rien installer). Un texte déjà modifié dans l'administration est gardé.

from django.db import migrations

ANCIEN_SLOGAN = "Publiez sur YouTube, depuis votre assistant IA, des vidéos avec votre propre voix."
NOUVEAU_SLOGAN = ("Demandez une vidéo à votre assistant IA, même depuis votre téléphone : elle est fabriquée avec votre "
                  "voix sur nos serveurs et publiée sur votre chaîne YouTube. Rien à installer.")
ANCIENNE_DESCRIPTION = ("API et connecteur MCP (OAuth 2.1) qui permettent à un assistant IA de préparer une vidéo, "
                        "de la narrer avec la voix de l'utilisateur et de la publier sur sa chaîne YouTube.")
NOUVELLE_DESCRIPTION = (
    "Vous demandez une vidéo à votre assistant IA (Claude, ChatGPT…), sur ordinateur ou sur téléphone. Le script, "
    "la voix et la vidéo sont fabriqués sur nos serveurs, puis la vidéo arrive sur votre chaîne YouTube en quelques "
    "minutes. Vous n'installez rien et votre ordinateur ne calcule rien.\n\n"
    "Bêta : les places sont limitées pendant la vérification de l'application par Google. Commencez gratuitement, "
    "puis passez au plan Créateur quand vous publiez souvent.")


def passer_en_beta(apps, schema_editor):
    Product = apps.get_model("catalog", "Product")
    for produit in Product.objects.filter(slug="youtube-uploader"):
        if produit.status == "live":
            produit.status = "beta"
        if produit.tagline == ANCIEN_SLOGAN:
            produit.tagline = NOUVEAU_SLOGAN
        if produit.description == ANCIENNE_DESCRIPTION:
            produit.description = NOUVELLE_DESCRIPTION
        produit.save(update_fields=["status", "tagline", "description"])


class Migration(migrations.Migration):

    dependencies = [
        ("catalog", "0001_initial"),
    ]

    operations = [
        migrations.RunPython(passer_en_beta, migrations.RunPython.noop),
    ]
