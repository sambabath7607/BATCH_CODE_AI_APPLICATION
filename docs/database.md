# Base de données

> Conçue avant le code (section 6 du cahier des charges). PostgreSQL en production, SQLite en local.
> Toutes les tables ont une clé primaire `id` (BigAutoField). Les montants sont des `Decimal(10,2)` ; les devises en code ISO (`cad`).

## Correspondance avec la liste du cahier des charges

| Domaine demandé | Modèle | Application |
|---|---|---|
| USER | `User` (existant, étendu) | accounts |
| PROFILE | `Profile` (1-1 avec User) | accounts |
| ROLE | `Role` + `User.role` (rôle principal) + `User.extra_roles` (M2M) | accounts |
| PERMISSION | `auth.Permission` reliées à un `auth.Group` par rôle (`Role.group`) | accounts / Django |
| PRODUCT, PRODUCT_CATEGORY, PRODUCT_FEATURE, PRODUCT_VERSION | `Product`, `ProductCategory`, `ProductFeature`, `ProductVersion`, `ProductImage` | catalog |
| COURSE, COURSE_CATEGORY, MODULE, LESSON | `Course`, `Category`, `Module`, `Lesson` (existants) | courses |
| ENROLLMENT, PROGRESS, CERTIFICATE | `Enrollment` (porte le code du certificat), `LessonProgress` (existants) | learning |
| ORDER, ORDER_ITEM (formations) | `marketplace.Order`, `marketplace.OrderItem` (existants, spécialisés : professeur, commission) | marketplace |
| ORDER, ORDER_ITEM (tout le reste) | `billing.Order`, `billing.OrderItem` (génériques) | billing |
| PAYMENT, INVOICE | `Payment`, `Invoice` (pour **tous** les paiements, formations comprises) | billing |
| SUBSCRIPTION, SUBSCRIPTION_PLAN | `Subscription`, `SubscriptionPlan` | billing |
| AI_AGENT, AI_MODEL, AI_PROVIDER, AI_AGENT_CONFIGURATION | `AIAgent`, `AIModel`, `AIProvider`, `AgentConfiguration`, + `AgentTool`, `AgentKnowledge` | agents |
| AI_CONVERSATION, AI_MESSAGE, AI_USAGE | `AIConversation`, `AIMessage`, `AIUsage` | agents |
| WORKFLOW, WORKFLOW_STEP, INTEGRATION, AUTOMATION_EXECUTION | `Workflow`, `WorkflowStep`, `Integration`, `AutomationExecution`, + `ExecutionLog` | automation |
| NOTIFICATION | `Notification` (existant) | notifications |
| SUPPORT_TICKET | `SupportTicket`, `TicketMessage` | support |
| BLOG_POST, DOCUMENTATION_PAGE | `BlogPost`, `DocumentationPage` | content |
| (ajouts) | `ServicePackage`, `QuoteRequest` (services vendus), `AuditLog` (journal d'audit) | solutions, core |

## Schéma des relations

```
User 1─1 Profile
User *─1 Role (rôle principal, champ `role`)      User *─* Role (rôles supplémentaires)      Role 1─1 auth.Group ─* Permission

ProductCategory 1─* Product 1─* ProductFeature
                          ├─* ProductVersion
                          ├─* ProductImage
                          ├─* SubscriptionPlan (billing)
                          └─* DocumentationPage (content)

AIProvider 1─* AIModel 1─* AIAgent 1─1 AgentConfiguration
                             AIAgent *─* AgentTool       AIAgent 1─* AgentKnowledge
                             AIAgent 0..1─1 Product (si l'agent est vendu comme produit)
User 1─* AIConversation *─1 AIAgent       AIConversation 1─* AIMessage
AIUsage *─1 User, *─1 AIAgent, *─1 AIModel, 0..1─1 AIMessage

User 1─* Integration      User 1─* Workflow 1─* WorkflowStep *─0..1 Integration
Workflow 1─* AutomationExecution 1─* ExecutionLog *─0..1 WorkflowStep

User 1─* billing.Order 1─* billing.OrderItem ─> objet vendu (ServicePackage, Product, AIAgent…) par type + id
SubscriptionPlan ─> Product | AIAgent | Academy (division) ; User 1─* Subscription *─1 SubscriptionPlan
Payment *─0..1 billing.Order | marketplace.Order | Subscription ; Payment 1─0..1 Invoice

ServicePackage (division) 1─* QuoteRequest *─0..1 User
User 1─* SupportTicket 1─* TicketMessage ; SupportTicket *─0..1 Product
BlogPost *─1 User (auteur) ; DocumentationPage *─0..1 Product, *─0..1 DocumentationPage (parent)
AuditLog *─0..1 User (acteur) ─> objet visé par type + id
```

## Tables principales et champs clés

### accounts
- **User** (existant) : `role` (choix : user, student, customer, instructor, staff, admin, superadmin), `extra_roles` (M2M Role), courriel unique, 2FA…
- **Role** : `slug` (unique), `name`, `description`, `group` (1-1 auth.Group), `is_system`, `created_at`. Ajouter un rôle = une ligne, sans code.
- **Profile** : `user` (1-1), `avatar`, `company`, `job_title`, `phone`, `country`, `website`, `marketing_opt_in`.

### catalog (Batch Software)
- **ProductCategory** : `name`, `slug`, `division`, `position`.
- **Product** : `name`, `slug` (unique, index), `division` (software / ai / automation), `product_type` (saas, web_app, api, dev_tool, ai_agent, automation), `category`, `tagline`, `description`, `logo`, `status` (draft, beta, live, deprecated — index), `website_url`, `docs_url`, `price_from`, `pricing_note`, `current_version`, `is_featured`, `position`, `seo_title`, `seo_description`, dates.
- **ProductFeature** : `product`, `title`, `description`, `icon`, `position`.
- **ProductVersion** : `product`, `version`, `notes`, `released_at` ; unique (`product`, `version`).
- **ProductImage** : `product`, `image`, `alt`, `position`.

### billing
- **SubscriptionPlan** : `name`, `slug`, `division`, `product` (null), `agent` (null), `price`, `currency`, `interval` (month/year), `trial_days`, `features` (JSON), `ai_messages_per_month`, `automation_runs_per_month`, `grants_academy` (accès à tous les cours de l'Academy), `is_active`, `is_featured`, `position`, `stripe_price_id`.
- **Subscription** : `user`, `plan`, `status` (incomplete, trialing, active, past_due, canceled, unpaid — index), `stripe_subscription_id` (unique), `current_period_end`, `cancel_at_period_end`, `started_at`, `canceled_at`.
- **Order** : `user`, `status` (pending, paid, failed, refunded, canceled), `kind` (one_time, deposit), `subtotal`, `tax_amount`, `tax_detail`, `total`, `currency`, `stripe_session_id` (index), `stripe_payment_intent`, `note`, dates. Numéro affiché : `BCI-000123`.
- **OrderItem** : `order`, `content_type` + `object_id` (objet vendu), `description`, `unit_price`, `quantity`, `amount`.
- **Payment** : `user`, `kind` (one_time, subscription, renewal, refund), `status` (succeeded, refunded, partially_refunded, failed), `amount`, `currency`, `order` (billing, null), `academy_order` (marketplace, null), `subscription` (null), `provider` (stripe), `provider_reference` (unique : identifiant Stripe → idempotence des webhooks), `refunded_amount`, `created_at` (index).
- **Invoice** : `number` (unique, `FAC-2026-000001`), `user`, `payment` (1-1), `subtotal`, `tax_amount`, `total`, `currency`, `billing_name`, `billing_email`, `pdf`, `issued_at`.

### solutions
- **ServicePackage** : `division`, `name`, `slug`, `summary`, `description`, `deliverables` (JSON), `price`, `deposit_percent`, `delivery_days`, `is_featured`, `is_active`, `position`.
- **QuoteRequest** : `package` (null), `division`, `user` (null), `name`, `email`, `company`, `budget`, `message`, `status` (new, contacted, won, lost), `created_at`.

### agents (Batch AI)
- **AIProvider** : `name`, `slug`, `kind` (anthropic, openai, openai_compatible, fake), `base_url`, `api_key_env` (**nom** de la variable d'environnement), `is_active`.
- **AIModel** : `provider`, `name`, `model_id`, `input_cost_per_mtok`, `output_cost_per_mtok`, `context_window`, `max_output_tokens`, `is_active`.
- **AIAgent** : `name`, `slug`, `category` (agent, copilot, assistant, solution), `tagline`, `description`, `system_prompt`, `model`, `tools` (M2M AgentTool), `status` (draft, beta, live, archived), `access` (public = tout compte connecté, subscribers, staff), `product` (null), `messages_per_day`, `icon`, `position`.
- **AgentConfiguration** : `agent` (1-1), `temperature`, `max_tokens`, `history_messages`, `extra` (JSON).
- **AgentTool** : `name`, `slug`, `description`, `handler` (clé du registre d'outils), `input_schema` (JSON), `is_active`.
- **AgentKnowledge** : `agent`, `title`, `content`, `file`, `position`.
- **AIConversation** : `user`, `agent`, `title`, `created_at`, `updated_at` (index user + updated_at).
- **AIMessage** : `conversation`, `role` (user, assistant, tool, error), `content`, `status` (pending, done, error), `created_at`.
- **AIUsage** : `user`, `agent`, `model`, `message`, `input_tokens`, `output_tokens`, `cost`, `latency_ms`, `success`, `error`, `created_at` (index user + date).

### automation (Batch Automation)
- **Integration** : `owner`, `name`, `kind` (email, webhook, http, slack, discord, google, microsoft, crm), `config` (JSON, sans secret), `secret_env` (nom de variable), `is_active`.
- **Workflow** : `owner`, `name`, `slug`, `description`, `trigger_type` (manual, schedule, webhook, event), `trigger_config` (JSON), `schedule_minutes`, `next_run_at`, `webhook_token` (unique), `event_name`, `status` (draft, active, paused), `max_retries`.
- **WorkflowStep** : `workflow`, `position`, `name`, `kind` (action, condition), `action` (clé d'action), `integration` (null), `config` (JSON), `condition_field`, `condition_operator`, `condition_value`, `on_false` (stop, skip_next).
- **AutomationExecution** : `workflow`, `status` (pending, running, succeeded, failed, retrying), `trigger` (source), `payload` (JSON), `context` (JSON), `attempts`, `error`, `started_at`, `finished_at`, `created_at` (index workflow + date).
- **ExecutionLog** : `execution`, `step` (null), `level` (info, warning, error), `message`, `data` (JSON), `created_at`.

### support, content, core
- **SupportTicket** : `user`, `subject`, `category` (billing, technical, course, product, other), `priority`, `status` (open, waiting, answered, closed), `product` (null), `assigned_to` (null), dates.
- **TicketMessage** : `ticket`, `author`, `body`, `is_staff_reply`, `created_at`.
- **BlogPost** : `title`, `slug`, `division`, `excerpt`, `body`, `cover`, `author`, `status` (draft, published), `published_at` (index), `seo_title`, `seo_description`.
- **DocumentationPage** : `title`, `slug`, `section`, `product` (null), `parent` (null), `body`, `position`, `is_published` ; unique (`section`, `slug`).
- **AuditLog** : `actor` (null), `action`, `target_type`, `target_id`, `target_repr`, `ip`, `data` (JSON), `created_at` (index).

## Migrations

Une migration par application, sans modifier les tables existantes sauf `accounts.User` (nouveaux choix de rôle et rôles supplémentaires)
et une migration de données qui crée les rôles et leurs groupes de permissions.
