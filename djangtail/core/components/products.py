from django_unicorn.components import UnicornView
from core.models import Product
from django.http import HttpResponseRedirect
from django.urls import reverse


class ProductsView(UnicornView):
    visible_count = 8
    products = []
    modal_product = []
    modal_product_id:int = None
    display_modal:bool = False

    slides = []
    index = 0
    total = 0

    def mount(self):
        # Charger tous les services
        self.products = Product.objects.filter(popular=True)
    
    def next(self):
        self.index = (self.index + 1) % self.total

    def prev(self):
        self.index = (self.index - 1) % self.total
        

    def load_more(self):
        print("c'est clicked")
        self.visible_count += 4
        
    def load_less(self):
        self.visible_count -= 4

    def go_to_product(self):
        return self.redirect("products/")
    
    def show_modal(self, product_id):
        print("SHOW MODAL TRIGGERED AVEC :", product_id)
        self.modal_product_id = product_id
        self.modal_product = Product.objects.get(id=self.modal_product_id)
        self.slides = list(self.modal_product.images.all())
        print(self.slides)
        self.index = 0
        self.total = len(self.slides)
        self.display_modal = True
    
    def next(self):
        if self.total:
            self.index = (self.index + 1) % self.total

    def prev(self):
        if self.total:
            self.index = (self.index - 1) % self.total
    
    def close_modal(self):
        self.display_modal = False

    def go_to_product(self):
        return HttpResponseRedirect(reverse('products'))
