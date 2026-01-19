from django.contrib import admin
from .models import *
from django.contrib.contenttypes.admin import GenericTabularInline

class ImageInline(GenericTabularInline):
    model = Image
    extra = 1  # Nombre de formulaires vides à afficher
    fields = ['image', 'is_primary']

admin.site.register(Image)
class ImageAdmin(admin.ModelAdmin):
    list_display = ['id', 'get_object_name', 'is_primary', 'created_at']
    list_filter = ['is_primary', 'content_type', 'created_at']
    readonly_fields = ['content_type', 'object_id', 'created_at']

    def get_admin_name(self, obj):
        return str(obj.content_object)



@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ['name', 'price', 'category', 'popular', 'created_at']
    list_filter = ['popular', 'category', 'created_at']
    search_fields = ['name', 'description']
    inlines = [ImageInline]

admin.site.register(Category)

@admin.register(Service)
class ServiceAdmin(admin.ModelAdmin):
    list_display = ['name', 'price', 'created_at']
    list_filter = ['created_at']
    search_fields = ['name', 'description']
    inlines = [ImageInline]

admin.site.register(CustomUser)
admin.site.register(OtpToken)
admin.site.register(Order)
admin.site.register(OrderItem)