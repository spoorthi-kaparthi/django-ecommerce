from django.shortcuts import render, get_object_or_404, redirect
from django.contrib import messages
from .models import Product, Order, OrderItem
from .forms import RegisterForm
from django.contrib.auth import authenticate, login, logout


def home(request):
    products = Product.objects.all()
    return render(request, 'home.html', {'products': products})


def product_detail(request, id):
    product = get_object_or_404(Product, id=id)
    return render(request, 'product_detail.html', {'product': product})


def add_to_cart(request, id):
    product = get_object_or_404(Product, id=id)

    quantity = int(request.POST.get('quantity', 1))

    if quantity < 1:
        quantity = 1

    if quantity > product.stock:
        messages.error(request, 'Not enough stock available.')
        return redirect('product_detail', id=product.id)

    cart = request.session.get('cart', {})

    product_id = str(product.id)

    current_quantity = cart.get(product_id, 0)

    if current_quantity + quantity > product.stock:
        messages.error(request, 'You cannot add more than the available stock.')
        return redirect('product_detail', id=product.id)

    cart[product_id] = current_quantity + quantity

    request.session['cart'] = cart
    request.session.modified = True

    messages.success(request, 'Product added to cart!')

    return redirect('cart')
def cart(request):
    cart_data = request.session.get('cart', {})

    products = []
    total = 0

    for product_id, quantity in cart_data.items():
        try:
            product = Product.objects.get(id=product_id)
        except Product.DoesNotExist:
            continue

        subtotal = product.price * quantity
        total += subtotal

        products.append({
            'product': product,
            'quantity': quantity,
            'subtotal': subtotal,
        })

    return render(request, 'cart.html', {
        'products': products,
        'total': total,
    })
def checkout(request):
    cart_data = request.session.get('cart', {})

    if not cart_data:
        messages.error(request, 'Your cart is empty.')
        return redirect('cart')

    products = []
    total = 0

    for product_id, quantity in cart_data.items():

        try:
            product = Product.objects.get(id=product_id)
        except Product.DoesNotExist:
            continue

        if quantity > product.stock:
            messages.error(
                request,
                f'Not enough stock for {product.name}.'
            )
            return redirect('cart')

        subtotal = product.price * quantity
        total += subtotal

        products.append({
            'product': product,
            'quantity': quantity,
            'subtotal': subtotal,
        })

    if request.method == 'POST':

        shipping_address = request.POST.get(
            'shipping_address'
        )

        if not shipping_address:
            messages.error(
                request,
                'Please enter your shipping address.'
            )

            return render(
                request,
                'checkout.html',
                {
                    'products': products,
                    'total': total,
                }
            )

        order = Order.objects.create(
            user=request.user,
            total_amount=total,
            shipping_address=shipping_address,
            status='Pending'
        )

        for item in products:

            product = item['product']
            quantity = item['quantity']

            OrderItem.objects.create(
                order=order,
                product=product,
                quantity=quantity,
                price=product.price
            )

            product.stock -= quantity
            product.save()

        request.session['cart'] = {}
        request.session.modified = True

        messages.success(
            request,
            'Your order has been placed successfully!'
        )

        return redirect(
            'order_success',
            order_id=order.id
        )

    return render(
        request,
        'checkout.html',
        {
            'products': products,
            'total': total,
        }
    )
def order_success(request, order_id):
    order = get_object_or_404(
        Order,
        id=order_id,
        user=request.user
    )

    items = OrderItem.objects.filter(order=order)

    return render(
        request,
        'order_success.html',
        {
            'order': order,
            'items': items,
        }
    )
def my_orders(request):
    if not request.user.is_authenticated:
        return redirect('login')

    orders = Order.objects.filter(
        user=request.user
    ).order_by('-order_date')

    return render(
        request,
        'orders.html',
        {'orders': orders}
    )
def register(request):
    if request.user.is_authenticated:
        return redirect('home')

    if request.method == 'POST':
        form = RegisterForm(request.POST)

        if form.is_valid():
            user = form.save()

            messages.success(
                request,
                'Your account has been created successfully!'
            )

            return redirect('login')
    else:
        form = RegisterForm()

    return render(
        request,
        'register.html',
        {'form': form}
    )
def user_login(request):
    if request.user.is_authenticated:
        return redirect('home')

    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')

        user = authenticate(
            request,
            username=username,
            password=password
        )

        if user is not None:
            login(request, user)

            messages.success(
                request,
                'You have logged in successfully!'
            )

            return redirect('home')

        messages.error(
            request,
            'Invalid username or password.'
        )

    return render(request, 'login.html')
def user_logout(request):
    logout(request)

    messages.success(
        request,
        'You have been logged out successfully.'
    )

    return redirect('home')