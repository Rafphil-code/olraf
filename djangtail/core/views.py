from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.models import User
from django.contrib.auth import authenticate,login,logout
from django.core.mail import send_mail
from django.conf import settings
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from .models import *
from django.db.models import F
from django.core.paginator import Paginator
from django.core.validators import validate_email
from .forms import RegisterForm
from django.contrib.auth import get_user_model
from django.utils import timezone
import requests, json
import uuid
from django.http import JsonResponse, HttpResponse

# Create your views here.

def index(request):
    products_vogue = Product.objects.filter(popular=True)
    services = Service.objects.all()
    return render(request, 'main.html', { 'services' : services})

def send_email(request):
    referer = request.META.get('HTTP_REFERER')
    if request.method == "POST":
        email = request.POST.get('mail','').strip()
        name = request.POST.get('name','').strip()
        message = request.POST.get('message','').strip()
        if not email or not name or not message:
            messages.error(request, "Tous les champs sont obligatoires !")
            return redirect(referer)
        else:
            valide_mail = validate_email(email)
            if valide_mail == None:
                object = f"MESSAGE DE {name} ! Voici mon Mail : {email}"
                sender = settings.EMAIL_HOST_USER
                receiver = [settings.EMAIL_HOST_USER]
                sent_status = send_mail(
                    object,
                    message,
                    sender,
                    receiver,
                    fail_silently=True
                )
            else:
                messages.error(request, "Corrigeez votre Mail puis réessayez !")
        if sent_status == 1:
            messages.success(request, "Email envoyé!")
        return redirect('index')
    

def products(request):

    products = Product.objects.all()

    categories = Category.objects.all()

    paginator = Paginator(products, 5)  # 4 produits par page
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    return render(request, 'products.html')

def services(request):
    all_services = Service.objects.all()
    return render(request, 'services.html', {'services' : all_services})

def get_service_filtered(request, id):
    service = Service.objects.get(id = id)
    service_images = service.images.all()
    return render(request, 'service.html', {'service' : service, 'service_images': service_images})

@login_required
def carts(request):
    return render(request, 'cart.html')

@login_required
def add_item(request, product_id):
        
        product = get_object_or_404(Product, id = product_id)
        user = request.user
        item, created = UserItem.objects.get_or_create(user=user, product=product)
        messages.success(request, f"{product.name} est bien ajouté ")
        if not created:
            item.quantity = F('quantity') + 1
            item.save()
        user_products = UserItem.objects.filter(user=user)

        cart_count = 0
        if request.user.is_authenticated:
            cart_count = UserItem.objects.filter(user=request.user).count()
        request.session['cart_count'] = cart_count
        
        return redirect('carts')

def login_user(request):
    if request.user.is_authenticated:
        return redirect('index')
    
    if request.method == 'POST':
        username = request.POST.get('username').strip()
        password = request.POST.get('password').strip()
        user = authenticate(request, username=username, password=password)

        if user is not None:
            login(request,user)
            messages.success(request, f"Bienvenue {user.username}")
            return redirect('index')
        else:
            messages.error(request, "Nom d'utilisateur ou mot de passe incorrect.")

    return render(request, 'login.html')

def logout_user(request):
    logout(request)
    messages.success(request, "Vous êtes bien déconnecté")
    return redirect('index')

def sign_in(request):
    form = RegisterForm()
    if request.method == "POST":
        form = RegisterForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Votre compte a bien été créé, Reste à l'activer")
            return redirect("verify_email", username=request.POST['username'])
    context = {"form" : form}
    return render(request, 'sign_in.html', context)

def verify_email(request, username):
    user = get_user_model().objects.get(username=username)
    user_otp = OtpToken.objects.filter(user=user).last()

    if request.method == "POST":
        print("post called")
        if user_otp.otp_code == request.POST['otp_code']:
            #Je vais checker si la durée n'est pas dépassée
            if user_otp.otp_expires_at > timezone.now():
                user.is_active = True
                user.save()
                messages.success(request, "votre Compte est activé, vous pouvez désormais vous connecter")
                return redirect("login")
            else:
                messages.error(request, "Votre code est expiré, veuillez redemander un code OTP")
                return redirect("verify_email", username=user.username)
        else:
            messages.error(request, "Vous avez saisi un code incorrecte!")
            return redirect("verify_email", username=user.username)

    context = {}
    return render(request, "otp_token.html", context)

def payment(request):
    user = request.user
    cart_items = UserItem.objects.filter(user=user)
    total_amount = 2000 #sum(i.product.price * i.quantity for i in cart_items)
    try:
        api_key = settings.FEDAPAY_SECRET_KEY
        base_url = "https://sandbox-api.fedapay.com/v1"
    
        headers = {
            "Authorization" : f"Bearer {api_key}",
            "Content-Type" : "application/json"
        }

        payload = {
            "description" : "Paiement d'une commande",
            "amount" : int(total_amount),
            "currency" : {
                "iso" : "XOF"
            },
            "callback_url" : request.build_absolute_uri('/payment/callback'), #Je dois revoir cette partie
            "customer" : {
                "firstname" : request.user.username,
                "email" : request.user.email,
            }
        }

        # Maintenant je crée la transaction qui sera mis en pending par défaut
        response = requests.post(
            f"{base_url}/transactions",
            headers=headers,
            json = payload
        )

        if response.status_code == 200 or response.status_code == 201:
            transaction_data = response.json()
            transaction_id = transaction_data['v1/transaction']['id']
            transaction_reference = transaction_data['v1/transaction']['reference']
            payment_url = transaction_data['v1/transaction']['payment_url']
            order = Order.objects.create(
                user=user,
                total_amount = total_amount,
                reference = str(uuid.uuid4()),
                status = "pending",
                transaction_id = transaction_id

            )

            for item in cart_items:
                OrderItem.objects.create(
                    order = order,
                    product = item.product,
                    quantity = item.quantity,
                    price = item.product.price
                )

            cart_items.delete()
            request.session['cart_count'] = 0


            return redirect(payment_url)
        else:
            print(f"Erreur lors de la création de la transaction : {response.text}")
            return redirect('cart')

    except Exception as e:
        print(f"Erreur : {str(e)}")

def payment_callback(request):
    if request.method == 'GET':
        status = request.GET.get('status')
        transaction_id = request.GET.get('id')
    else:
        status = request.POST.get('status')
        transaction_id = request.POST.get('id')

    if not transaction_id:
        return HttpResponse("Transaction ID manquant", status=400)
    
    try:
        api_key = settings.FEDAPAY_SECRET_KEY
        base_url = "https://sandbox-api.fedapay.com/v1"
        headers = {
            "Authorization" : f"Bearer {api_key}",
            "Content-Type" : "application/json"
        }

        response = requests.get(
            f"{base_url}/transactions/{transaction_id}",
            headers=headers
        )

        if response.status_code == 200:
            transaction_data = response.json()
            verified_status = transaction_data['v1/transaction']['status']
            amount = transaction_data['v1/transaction']['amount']

            print(f"Transaction vérifiée - Status: {verified_status}, Montant: {amount}")

            if verified_status == 'approved':
                print("enterred")
                order = Order.objects.get(transaction_id=transaction_id)
                order.status = 'paid'
                payment_reference = order.reference
                order.save()
                context = {
                    "payment_reference" : payment_reference,
                    "payment_status" : "Paiement effectué"
                }
                return render(request, "payment_result.html", context)
    except Exception as e:
        print(f"Erreur : {str(e)}")


