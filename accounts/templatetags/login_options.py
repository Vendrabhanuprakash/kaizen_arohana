"""Return only usable OAuth options; never expose app credentials to templates."""
from allauth.socialaccount.adapter import get_adapter
from django import template
from django.core.exceptions import MultipleObjectsReturned, ObjectDoesNotExist

register = template.Library()


@register.simple_tag(takes_context=True)
def configured_login_providers(context):
    request = context.get("request")
    adapter = get_adapter(request)
    providers = []
    for provider in ("google", "github", "facebook"):
        try:
            app = adapter.get_app(request, provider)
        except (ObjectDoesNotExist, MultipleObjectsReturned):
            continue
        if app.client_id and app.secret and not app.settings.get("hidden"):
            providers.append(provider)
    return providers
