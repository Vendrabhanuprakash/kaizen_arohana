from django.conf import settings

def site_branding(request):
    return {"SITE_BRAND_NAME": settings.SITE_BRAND_NAME}