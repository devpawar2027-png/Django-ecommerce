from django.conf import settings
from django.db import models
from django.utils.text import slugify


class Blog(models.Model):
    title = models.CharField(max_length=255)
    slug = models.SlugField(max_length=220, unique=True, blank=True)
    author = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, related_name='blogs')
    content = models.TextField()
    excerpt = models.CharField(max_length=400, blank=True)
    featured_image = models.ImageField(upload_to='blogs/', blank=True, null=True)
    category_name = models.CharField(max_length=100, default='E-Commerce & Tech')
    is_published = models.BooleanField(default=True)
    views_count = models.PositiveIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'blogs'
        verbose_name = 'Blog'
        verbose_name_plural = 'Blogs'
        ordering = ['-created_at']

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.title)
        if not self.excerpt and self.content:
            self.excerpt = self.content[:200] + '...'
        super().save(*args, **kwargs)

    def __str__(self):
        return self.title


class WebsiteSetting(models.Model):
    website_name = models.CharField(max_length=150, default='ShopNex India')
    tagline = models.CharField(max_length=250, default="India's Trusted Online Shopping Destination")
    logo = models.ImageField(upload_to='settings/', blank=True, null=True, help_text="Company / Website Logo")
    favicon = models.ImageField(upload_to='settings/', blank=True, null=True, help_text="Website Favicon")
    primary_color = models.CharField(max_length=20, default='#0d6efd', help_text="Primary Brand Color (Hex: #0d6efd, #ff9900, etc.)")
    secondary_color = models.CharField(max_length=20, default='#ff9900', help_text="Secondary Accent Color (Hex: #ff9900, #f3a847, etc.)")
    navbar_color = models.CharField(max_length=20, default='#131921', help_text="Navbar Background Color (Hex: #131921 Amazon style, #2874f0 Flipkart style)")
    footer_color = models.CharField(max_length=20, default='#232f3e', help_text="Footer Background Color (Hex: #232f3e, #172337)")
    gst_number = models.CharField(max_length=50, default='27AAAAA0000A1Z5', help_text="GSTIN Number for Invoices")
    contact_email = models.EmailField(default='support@shopnex.in')
    contact_phone = models.CharField(max_length=30, default='+91 98765 43210')
    contact_address = models.TextField(default='Plot 42, Cyber City, Phase 2, Gurugram, Haryana, India - 122002')
    footer_text = models.CharField(max_length=300, default='© 2026 ShopNex India Inc. All rights reserved. Made in India.')
    facebook_url = models.URLField(blank=True, default='https://facebook.com')
    instagram_url = models.URLField(blank=True, default='https://instagram.com')
    twitter_url = models.URLField(blank=True, default='https://twitter.com')
    banner_text = models.CharField(max_length=255, default='🔥 Mega Festival Sale Live! Flat 50% Off On Electronics + Extra 10% Instant Bank Discount! Use Code: FESTIVE10')

    class Meta:
        db_table = 'settings'
        verbose_name = 'Website Setting'
        verbose_name_plural = 'Website Settings'

    @classmethod
    def get_settings(cls):
        setting, _ = cls.objects.get_or_create(id=1)
        return setting

    def __str__(self):
        return f"{self.website_name} Configuration"
