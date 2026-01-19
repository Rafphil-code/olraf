from django.db import models
from django.contrib.auth.models import User
from django.contrib.auth.models import AbstractUser
from django.contrib.auth import get_user_model
import secrets
from django.conf import settings
from django.contrib.contenttypes.fields import GenericForeignKey, GenericRelation
from django.contrib.contenttypes.models import ContentType

#On personnalise la classe User 

class CustomUser(AbstractUser):
    email = models.EmailField(unique=True)

    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = ["username"]

    def __str__(self):
        return self.email
    
#Modèle Image
class Image(models.Model):
    content_type = models.ForeignKey(ContentType, on_delete=models.CASCADE)
    object_id = models.PositiveIntegerField()
    content_object = GenericForeignKey('content_type', 'object_id')
    image = models.ImageField(upload_to='images/')
    is_primary = models.BooleanField(default=False, verbose_name="Image principale")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-is_primary', '-created_at']
    def __str__(self):
        return f"Image {self.id} - {'Principale' if self.is_primary else 'Secondaire'}"



# Modèle Category
class Category(models.Model):
    name = models.CharField(max_length=100, unique=True)  
    description = models.TextField(blank=True, null=True)  
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name

# Modèle Product
class Product(models.Model):
    name = models.CharField(max_length=255)  # Nom du produit
    description = models.TextField() 
    image_url = models.ImageField(upload_to='products/', blank=True, null=True)
    images = GenericRelation(Image, related_query_name='products')
    price = models.DecimalField(max_digits=10, decimal_places=2)
    popular = models.BooleanField(default=False) 
    category = models.ForeignKey(Category, related_name='products', on_delete=models.CASCADE)  # Catégorie du produit
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name

    
class UserItem(models.Model):
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    quantity = models.PositiveIntegerField(default=1)
    added = models.DateTimeField(auto_now_add=True)

    def _str_(self):
        return self.product.name


# Modèle Service
class Service(models.Model):
    name = models.CharField(max_length=255)  # Nom du service
    description = models.TextField()  
    image_url = models.ImageField(upload_to='services/', blank=True, null=True)
    images = GenericRelation(Image, related_query_name='services')
    price = models.DecimalField(max_digits=10, decimal_places=3) 
    created_at = models.DateTimeField(auto_now_add=True)
    icon = models.CharField(max_length=100, blank=True, null=True)

    def __str__(self):
        return self.name

class OtpToken(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="otps")
    otp_code = models.CharField(max_length=6, default=secrets.token_hex(3))
    otp_created_at = models.DateTimeField(auto_now_add=True)
    otp_expires_at = models.DateTimeField(blank=True, null=True)

    def __str__(self):
        return self.user.username
    
class Order(models.Model):
    STATUS_CHOICES = [
        ('pending', 'En attente'),
        ('paid', 'Paye'),
        ('failed', 'Echoue'),
        ('Cancelled', 'Annule')
    ]

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    transaction_id = models.CharField(max_length=100, unique=True, null=True, blank=True)
    total_amount = models.DecimalField(max_digits=10, decimal_places=2)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    reference = models.CharField(max_length=100, unique=True)
    created_at = models.DateTimeField(auto_now_add=True)

class OrderItem(models.Model):
    order = models.ForeignKey(Order, related_name="items", on_delete=models.CASCADE)
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    quantity = models.PositiveIntegerField()
    price = models.DecimalField(max_digits=10, decimal_places=2)

    def __str__(self):
        return self.product.name


    
