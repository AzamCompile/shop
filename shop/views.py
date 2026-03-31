from django.contrib.auth.decorators import login_required
from django.shortcuts import render, get_object_or_404,redirect

from .models import Product, Order, OrderItem


def product_list(request):
    products = Product.objects.all()
    return render(request, 'shop/product_list.html', {'products': products})


@login_required
def create_order(request):
    products = Product.objects.all()

    if request.method == 'POST':
        selected_products = request.POST.getlist('products')

        if not selected_products:
            return render(request, 'shop/create_order.html', {
                'products': products,
                'error': "Kamida bitta mahsulot tanlang."
            })

        valid_items = []
        total_price = 0

        for product_id in selected_products:
            product = get_object_or_404(Product, id=product_id)
            quantity = request.POST.get(f'quantity_{product_id}')

            if not quantity:
                continue

            try:
                quantity = int(quantity)
            except ValueError:
                continue

            if quantity <= 0:
                continue

            if quantity > product.quantity:
                return render(request, 'shop/create_order.html', {
                    'products': products,
                    'error': f"{product.name} uchun omborda yetarli mahsulot yo'q."
                })

            item_total = product.price * quantity
            total_price += item_total

            valid_items.append({
                'product': product,
                'quantity': quantity,
                'price': product.price,
            })

        if not valid_items:
            return render(request, 'shop/create_order.html', {
                'products': products,
                'error': "Tanlangan mahsulotlar uchun to'g'ri quantity kiriting."
            })

        order = Order.objects.create(
            user=request.user,
            total_price=total_price
        )

        for item in valid_items:
            OrderItem.objects.create(
                order=order,
                product=item['product'],
                quantity=item['quantity'],
                price=item['price']
            )

            item['product'].quantity -= item['quantity']
            item['product'].save()

        return redirect('order_success')

    return render(request, 'shop/create_order.html', {'products': products})


@login_required
def order_success(request):
    latest_order = Order.objects.filter(user=request.user).order_by('-id').first()
    return render(request, 'shop/order_success.html', {'order': latest_order})


@login_required
def order_detail(request, order_id):
    order = get_object_or_404(Order, id=order_id, user=request.user)
    return render(request, 'shop/order_detail.html', {'order': order})
