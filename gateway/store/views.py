import requests
from django.shortcuts import render, redirect
from django.contrib import messages
from django.conf import settings


CUSTOMER_URL    = settings.CUSTOMER_SERVICE_URL
BOOK_URL        = settings.BOOK_SERVICE_URL
CART_URL        = settings.CART_SERVICE_URL
ORDER_URL       = settings.ORDER_SERVICE_URL
REVIEW_URL      = settings.REVIEW_SERVICE_URL
RECOMMENDER_URL = settings.RECOMMENDER_SERVICE_URL


def get_customer_from_session(request):
    return request.session.get('customer')


def login_required_view(view_func):
    def wrapper(request, *args, **kwargs):
        if not request.session.get('customer'):
            messages.warning(request, 'Please login to continue.')
            return redirect('login')
        return view_func(request, *args, **kwargs)
    return wrapper


# ──────────────────────────────────────────
#  Auth
# ──────────────────────────────────────────

def index(request):
    customer = get_customer_from_session(request)
    try:
        resp = requests.get(f'{BOOK_URL}/api/books/', timeout=5)
        books = resp.json() if resp.status_code == 200 else []
    except Exception:
        books = []
    return render(request, 'store/index.html', {'books': books[:8], 'customer': customer})


def login_view(request):
    if request.session.get('customer'):
        return redirect('index')
    if request.method == 'POST':
        email = request.POST.get('email', '').strip()
        password = request.POST.get('password', '').strip()
        try:
            resp = requests.post(f'{CUSTOMER_URL}/api/customers/login/', json={
                'email': email,
                'password': password
            }, timeout=5)
            if resp.status_code == 200:
                data = resp.json()
                request.session['customer'] = data['customer']
                messages.success(request, f'Welcome back, {data["customer"]["name"]}!')
                return redirect('books')
            else:
                error = resp.json().get('error', 'Invalid credentials')
                messages.error(request, error)
        except Exception:
            messages.error(request, 'Cannot connect to authentication service.')
    return render(request, 'store/login.html')


def logout_view(request):
    request.session.flush()
    messages.success(request, 'Logged out successfully.')
    return redirect('index')


def register_view(request):
    if request.session.get('customer'):
        return redirect('index')
    if request.method == 'POST':
        name = request.POST.get('name', '').strip()
        email = request.POST.get('email', '').strip()
        password = request.POST.get('password', '').strip()
        phone = request.POST.get('phone', '').strip()
        address = request.POST.get('address', '').strip()
        try:
            resp = requests.post(f'{CUSTOMER_URL}/api/customers/register/', json={
                'name': name,
                'email': email,
                'password': password,
                'phone': phone,
                'address': address,
            }, timeout=5)
            if resp.status_code == 201:
                messages.success(request, 'Registration successful! Please login.')
                return redirect('login')
            else:
                errors = resp.json()
                for field, errs in errors.items():
                    if isinstance(errs, list):
                        for e in errs:
                            messages.error(request, f'{field}: {e}')
                    else:
                        messages.error(request, f'{field}: {errs}')
        except Exception:
            messages.error(request, 'Cannot connect to registration service.')
    return render(request, 'store/register.html')


# ──────────────────────────────────────────
#  Books
# ──────────────────────────────────────────

def books_view(request):
    customer = get_customer_from_session(request)
    search = request.GET.get('search', '')
    category_id = request.GET.get('category', '')
    try:
        params = {}
        if search:
            params['search'] = search
        if category_id:
            params['category'] = category_id
        books_resp = requests.get(f'{BOOK_URL}/api/books/', params=params, timeout=5)
        books = books_resp.json() if books_resp.status_code == 200 else []
        cats_resp = requests.get(f'{BOOK_URL}/api/categories/', timeout=5)
        categories = cats_resp.json() if cats_resp.status_code == 200 else []
    except Exception:
        books = []
        categories = []
    return render(request, 'store/books.html', {
        'books': books,
        'categories': categories,
        'customer': customer,
        'search': search,
        'selected_category': category_id,
    })


def book_detail_view(request, book_id):
    customer = get_customer_from_session(request)
    try:
        resp = requests.get(f'{BOOK_URL}/api/books/{book_id}/', timeout=5)
        book = resp.json() if resp.status_code == 200 else None
    except Exception:
        book = None
    if not book:
        messages.error(request, 'Book not found.')
        return redirect('books')
    return render(request, 'store/book_detail.html', {'book': book, 'customer': customer})


# ──────────────────────────────────────────
#  Cart
# ──────────────────────────────────────────

@login_required_view
def cart_view(request):
    customer = get_customer_from_session(request)
    customer_id = customer['id']
    try:
        resp = requests.get(f'{CART_URL}/api/carts/{customer_id}/', timeout=5)
        cart = resp.json() if resp.status_code == 200 else None
    except Exception:
        cart = None
    return render(request, 'store/cart.html', {'cart': cart, 'customer': customer})


@login_required_view
def add_to_cart(request, book_id):
    customer = get_customer_from_session(request)
    customer_id = customer['id']
    if request.method == 'POST':
        try:
            book_resp = requests.get(f'{BOOK_URL}/api/books/{book_id}/', timeout=5)
            if book_resp.status_code != 200:
                messages.error(request, 'Book not found.')
                return redirect('books')
            book = book_resp.json()
            quantity = int(request.POST.get('quantity', 1))
            resp = requests.post(f'{CART_URL}/api/carts/{customer_id}/', json={
                'book_id': book['id'],
                'book_title': book['title'],
                'book_author': book.get('author', ''),
                'price': str(book['price']),
                'quantity': quantity,
            }, timeout=5)
            if resp.status_code in (200, 201):
                messages.success(request, f'Added "{book["title"]}" to cart!')
            else:
                messages.error(request, 'Failed to add to cart.')
        except Exception as e:
            messages.error(request, 'Service unavailable.')
    return redirect('book_detail', book_id=book_id)


@login_required_view
def remove_from_cart(request, item_id):
    try:
        requests.delete(f'{CART_URL}/api/carts/items/{item_id}/', timeout=5)
        messages.success(request, 'Item removed from cart.')
    except Exception:
        messages.error(request, 'Failed to remove item.')
    return redirect('cart')


@login_required_view
def update_cart_item(request, item_id):
    if request.method == 'POST':
        quantity = request.POST.get('quantity', 1)
        try:
            requests.put(f'{CART_URL}/api/carts/items/{item_id}/update/', json={
                'quantity': int(quantity)
            }, timeout=5)
            messages.success(request, 'Cart updated.')
        except Exception:
            messages.error(request, 'Failed to update cart.')
    return redirect('cart')


@login_required_view
def clear_cart(request):
    customer = get_customer_from_session(request)
    customer_id = customer['id']
    try:
        requests.delete(f'{CART_URL}/api/carts/{customer_id}/', timeout=5)
        messages.success(request, 'Cart cleared.')
    except Exception:
        messages.error(request, 'Failed to clear cart.')
    return redirect('cart')


# ──────────────────────────────────────────
#  Orders  (FR4)
# ──────────────────────────────────────────

@login_required_view
def checkout_view(request):
    """Show cart + shipping/payment selection, then place order."""
    customer = get_customer_from_session(request)
    customer_id = customer['id']

    # Fetch cart
    try:
        resp = requests.get(f'{CART_URL}/api/carts/{customer_id}/', timeout=5)
        cart = resp.json() if resp.status_code == 200 else None
    except Exception:
        cart = None

    if request.method == 'POST':
        if not cart or not cart.get('items'):
            messages.error(request, 'Your cart is empty.')
            return redirect('cart')

        pay_method  = request.POST.get('pay_method', 'cod')
        ship_method = request.POST.get('ship_method', 'standard')
        address     = request.POST.get('shipping_address', customer.get('address', ''))
        note        = request.POST.get('note', '')

        items = [
            {
                'book_id':    item['book_id'],
                'book_title': item['book_title'],
                'book_author': item.get('book_author', ''),
                'price':      str(item['price']),
                'quantity':   item['quantity'],
            }
            for item in cart.get('items', [])
        ]

        try:
            order_resp = requests.post(f'{ORDER_URL}/api/orders/', json={
                'customer_id':      customer_id,
                'customer_name':    customer['name'],
                'customer_email':   customer['email'],
                'shipping_address': address,
                'pay_method':       pay_method,
                'ship_method':      ship_method,
                'note':             note,
                'items':            items,
            }, timeout=10)

            if order_resp.status_code == 201:
                order = order_resp.json().get('order', {})
                messages.success(request, f'Order #{order.get("id")} placed successfully!')
                return redirect('my_orders')
            else:
                messages.error(request, 'Failed to place order. Please try again.')
        except Exception:
            messages.error(request, 'Order service unavailable.')

    return render(request, 'store/checkout.html', {
        'cart': cart,
        'customer': customer,
    })


@login_required_view
def my_orders_view(request):
    customer = get_customer_from_session(request)
    try:
        resp = requests.get(f'{ORDER_URL}/api/orders/list/', params={'customer_id': customer['id']}, timeout=5)
        orders = resp.json() if resp.status_code == 200 else []
    except Exception:
        orders = []
    return render(request, 'store/orders.html', {'orders': orders, 'customer': customer})


@login_required_view
def order_detail_view(request, order_id):
    customer = get_customer_from_session(request)
    try:
        resp = requests.get(f'{ORDER_URL}/api/orders/{order_id}/', timeout=5)
        order = resp.json() if resp.status_code == 200 else None
    except Exception:
        order = None
    if not order:
        messages.error(request, 'Order not found.')
        return redirect('my_orders')
    return render(request, 'store/order_detail.html', {'order': order, 'customer': customer})


@login_required_view
def cancel_order_view(request, order_id):
    try:
        requests.post(f'{ORDER_URL}/api/orders/{order_id}/cancel/', timeout=5)
        messages.success(request, 'Order cancelled.')
    except Exception:
        messages.error(request, 'Failed to cancel order.')
    return redirect('my_orders')


# ──────────────────────────────────────────
#  Reviews / Ratings  (FR5)
# ──────────────────────────────────────────

@login_required_view
def add_review_view(request, book_id):
    customer = get_customer_from_session(request)
    if request.method == 'POST':
        rating  = request.POST.get('rating', '5')
        comment = request.POST.get('comment', '')
        try:
            requests.post(f'{REVIEW_URL}/api/reviews/add/', json={
                'book_id':       book_id,
                'customer_id':   customer['id'],
                'customer_name': customer['name'],
                'rating':        int(rating),
                'comment':       comment,
            }, timeout=5)
            messages.success(request, 'Thank you for your review!')
        except Exception:
            messages.error(request, 'Review service unavailable.')
    return redirect('book_detail', book_id=book_id)


def book_detail_view(request, book_id):
    customer = get_customer_from_session(request)
    try:
        resp = requests.get(f'{BOOK_URL}/api/books/{book_id}/', timeout=5)
        book = resp.json() if resp.status_code == 200 else None
    except Exception:
        book = None
    if not book:
        messages.error(request, 'Book not found.')
        return redirect('books')

    # Fetch reviews
    reviews = []
    avg_rating = None
    try:
        rev_resp = requests.get(f'{REVIEW_URL}/api/reviews/', params={'book_id': book_id}, timeout=5)
        if rev_resp.status_code == 200:
            rev_data = rev_resp.json()
            reviews    = rev_data.get('reviews', [])
            avg_rating = rev_data.get('average_rating')
    except Exception:
        pass

    # Fetch similar books
    similar = []
    try:
        sim_resp = requests.get(f'{RECOMMENDER_URL}/api/recommend/similar/{book_id}/', timeout=5)
        similar = sim_resp.json() if sim_resp.status_code == 200 else []
    except Exception:
        pass

    return render(request, 'store/book_detail.html', {
        'book':       book,
        'customer':   customer,
        'reviews':    reviews,
        'avg_rating': avg_rating,
        'similar':    similar,
    })


# ──────────────────────────────────────────
#  Recommendations  (AI)
# ──────────────────────────────────────────

def recommendations_view(request):
    customer = get_customer_from_session(request)
    books = []
    strategy = 'top_rated'
    try:
        if customer:
            url = f'{RECOMMENDER_URL}/api/recommend/for-customer/{customer["id"]}/'
            strategy = 'personalized'
        else:
            url = f'{RECOMMENDER_URL}/api/recommend/top-rated/'
        resp = requests.get(url, timeout=8)
        books = resp.json() if resp.status_code == 200 else []
    except Exception:
        pass
    return render(request, 'store/recommendations.html', {
        'books':    books,
        'customer': customer,
        'strategy': strategy,
    })
