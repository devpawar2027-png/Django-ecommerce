from django.contrib import admin
from core.models import Blog, WebsiteSetting


@admin.register(Blog)
class BlogAdmin(admin.ModelAdmin):
    list_display = ('title', 'author', 'category_name', 'is_published', 'views_count', 'created_at')
    list_filter = ('is_published', 'category_name', 'created_at')
    search_fields = ('title', 'content')
    prepopulated_fields = {'slug': ('title',)}


@admin.register(WebsiteSetting)
class WebsiteSettingAdmin(admin.ModelAdmin):
    list_display = ('website_name', 'contact_email', 'contact_phone', 'gst_number', 'primary_color', 'navbar_color')

    def has_add_permission(self, request):
        # Only 1 setting object allowed
        return not WebsiteSetting.objects.exists()
