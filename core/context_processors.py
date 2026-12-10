from core.models import WebsiteSetting

def website_settings(request):
    """
    Injects website settings dynamically into all Django templates.
    Allows dynamic logo, website name, colors, and contact info.
    """
    settings_obj = WebsiteSetting.get_settings()
    return {
        'site_settings': settings_obj
    }
