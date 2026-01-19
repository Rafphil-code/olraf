from django_unicorn.components import UnicornView, QuerySetType
from django.contrib.auth.models import User
from core.models import UserItem
from django.db.models import F
from django.urls import reverse
from django.http import HttpResponseRedirect


class CartView(UnicornView):
    user_products : QuerySetType[UserItem] = None
    user_pk: int
    total_amount = None
    cart_count = 0

    def mount(self):
        self.user_pk = self.user = self.component_kwargs.get("user")
        self.user_products = UserItem.objects.filter(user_id=self.user_pk)
        self.total_amount = sum(item.product.price*item.quantity for item in self.user_products)

        if self.request.user.is_authenticated:
            self.cart_count = UserItem.objects.filter(user=self.request.user).count()
        self.request.session['cart_count'] = self.cart_count
        
    
    def delete_item(self,id):
        item = self.user_products.get(id=id)
        item.delete()
        self.user_products = UserItem.objects.filter(user_id=self.user_pk)
        self.cart_count = UserItem.objects.filter(user_id=self.user_pk).count()
        self.request.session['cart_count'] = self.cart_count
        self.request.session.modified = True

    def amount(self):
        self.total_amount = sum(item.product.price*item.quantity for item in self.user_products)
    
    def increase_qty(self,id):
        item = self.user_products.get(id=id)
        item.quantity += 1
        item.save()
        self.user_products = UserItem.objects.filter(user_id=self.user_pk)
        self.amount()

    def decrease_qty(self,id):
        item = self.user_products.get(id=id)
        if item.quantity > 1:
            item.quantity -= 1
            item.save()

        self.user_products = UserItem.objects.filter(user_id=self.user_pk)
        self.amount()
    
    def pay(self):
        self.request.session['total_amount'] = self.total_amount
        return HttpResponseRedirect(reverse('payment'))

