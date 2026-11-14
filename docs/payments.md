# Paiements, abonnements et factures

> Applications `billing` (commerce générique) et `solutions` (forfaits et devis). Les formations gardent leur propre
> parcours d'achat (`marketplace`), décrit dans le README.

## Ce qu'on peut vendre

| Quoi | Comment | Où le créer dans l'administration |
|---|---|---|
| Forfait de service (site, application, agent IA, automatisation) | Acompte payé en ligne (`deposit_percent`), solde à la livraison | Solutions → Forfaits de services |
| Projet sur mesure | Demande de devis → proposition → paiement | Solutions → Demandes de devis |
| Abonnement à un logiciel ou à un agent IA | Plan mensuel ou annuel relié à un produit du catalogue | Commerce → Plans d'abonnement (champ « Produit ») |
| Academy tout inclus | Plan avec « Donne accès à toute l'Academy » | Commerce → Plans d'abonnement |
| Formations | Achat existant (marketplace), mensualités, abonnement « Notions de base » | Formations |

## Parcours d'un paiement unique (forfait)

1. Le client clique « Réserver et payer l'acompte » → `solutions.services.book_package` crée une `billing.Order` (type acompte).
2. `billing.services.start_order_checkout` ouvre une session **Stripe Checkout** (`metadata.kind = billing_order`).
3. Stripe encaisse sur sa propre page : **aucune donnée de carte ne passe par nos serveurs ni n'est stockée**.
4. Stripe appelle le webhook `/paiement/webhook/` → signature vérifiée → `billing.ledger` inscrit le `Payment`,
   `billing.webhooks` confirme la commande (`fulfill_order` : idempotent, rôle « client », notification, courriel à `SALES_EMAIL`).
5. Une `Invoice` (numéro `FAC-AAAA-000001`) et son PDF sont créés en tâche de fond (`billing.tasks.issue_invoice`).

## Abonnements

- Création : `start_subscription_checkout` (Stripe Checkout en mode `subscription`, essai gratuit possible).
- **Renouvellement** : automatique chez Stripe ; chaque facture payée (`invoice.paid`) devient un `Payment` de type « renouvellement ».
- **Annulation** : depuis l'espace client, à la fin de la période payée (`cancel_at_period_end`) ; reprise possible avant la fin.
- Miroir local : `Subscription` est mis à jour par `customer.subscription.created/updated/deleted`.
- Filet de sécurité : la tâche `expire_ended_subscriptions` (toutes les heures) ferme un abonnement dont le webhook aurait été manqué.
- Academy tout inclus : les cours s'ouvrent comme pour l'abonnement « Notions de base » (inscriptions `via_membership`) ;
  à la fin de l'abonnement l'accès expire mais la progression est conservée.

## Remboursements

- Administration → Paiements → action « Rembourser entièrement (Stripe) », ou `billing.services.refund_payment(payment, amount)`.
- Un remboursement fait dans le tableau de bord Stripe arrive aussi par `charge.refunded` et met le registre à jour.
- Chaque remboursement crée une ligne `Payment` négative (type « remboursement ») : les revenus nets restent exacts.

## Registre des paiements (`billing.Payment`)

Un seul registre pour **tout** l'argent reçu : formations, mensualités, abonnement « Notions de base », sessions, forfaits,
abonnements aux logiciels et agents. Chaque ligne a une `source`, une `division` et une `provider_reference` **unique**
(identifiant Stripe) : un événement reçu deux fois n'est jamais compté deux fois. C'est la base du tableau des revenus
(objectif `REVENUE_MONTHLY_TARGET`, 10 000 $ par défaut).

## Sécurité des webhooks

- Signature vérifiée par `stripe.Webhook.construct_event` avec `STRIPE_WEBHOOK_SECRET` (requête refusée sinon : code 400).
- Le webhook est le seul point d'entrée qui confirme un paiement ; la page de retour vérifie aussi auprès de Stripe.
- Idempotence : commandes confirmées une seule fois, référence Stripe unique dans le registre, abonnements identifiés par leur id Stripe.

## Événements Stripe à activer (tableau de bord Stripe → Webhooks)

`checkout.session.completed`, `checkout.session.async_payment_succeeded`, `checkout.session.expired`, `invoice.paid`,
`invoice.payment_failed`, `customer.subscription.created`, `customer.subscription.updated`, `customer.subscription.deleted`,
`charge.refunded`, `account.updated`.

## Frais

Stripe ne coûte rien à l'installation ; il prélève une commission sur chaque paiement (tarif standard au Canada :
2,9 % + 0,30 $ par carte canadienne — **à vérifier** sur https://stripe.com/fr-ca/pricing avant de fixer les prix).
