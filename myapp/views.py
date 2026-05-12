from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Q, Count, Avg
from django.http import JsonResponse
from django.core.paginator import Paginator

from .models import Car, CarImage, Favorite, Review, Inquiry, Contact, Team
from .forms import (RegisterForm, CarForm, CarImageForm, ReviewForm,
                    InquiryForm, ContactForm, CarSearchForm)


# ─── Static pages ────────────────────────────────────────────────────────────

def home(request):
    featured_cars = Car.objects.filter(is_featured=True, is_available=True)[:6]
    recent_cars   = Car.objects.filter(is_available=True)[:8]
    team_members  = Team.objects.all()[:4]
    search_form   = CarSearchForm()
    return render(request, 'pages/home.html', {
        'featured_cars': featured_cars,
        'recent_cars':   recent_cars,
        'team_members':  team_members,
        'search_form':   search_form,
    })


def about(request):
    team_members = Team.objects.all()
    return render(request, 'pages/about.html', {'team_members': team_members})


def services(request):
    return render(request, 'pages/services.html')


def contact(request):
    if request.method == 'POST':
        form = ContactForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Your message has been sent! We will get back to you soon.')
            return redirect('contact')
    else:
        form = ContactForm()
    return render(request, 'pages/contact.html', {'form': form})


# ─── Cars ────────────────────────────────────────────────────────────────────

def car_list(request):
    cars = Car.objects.filter(is_available=True)
    form = CarSearchForm(request.GET or None)

    if form.is_valid():
        kw           = form.cleaned_data.get('keyword')
        brand        = form.cleaned_data.get('brand')
        car_type     = form.cleaned_data.get('car_type')
        condition    = form.cleaned_data.get('condition')
        fuel_type    = form.cleaned_data.get('fuel_type')
        transmission = form.cleaned_data.get('transmission')
        min_price    = form.cleaned_data.get('min_price')
        max_price    = form.cleaned_data.get('max_price')
        min_year     = form.cleaned_data.get('min_year')
        max_year     = form.cleaned_data.get('max_year')
        location     = form.cleaned_data.get('location')

        if kw:
            cars = cars.filter(Q(title__icontains=kw) | Q(model__icontains=kw) | Q(brand__icontains=kw))
        if brand:        cars = cars.filter(brand=brand)
        if car_type:     cars = cars.filter(car_type=car_type)
        if condition:    cars = cars.filter(condition=condition)
        if fuel_type:    cars = cars.filter(fuel_type=fuel_type)
        if transmission: cars = cars.filter(transmission=transmission)
        if min_price:    cars = cars.filter(price__gte=min_price)
        if max_price:    cars = cars.filter(price__lte=max_price)
        if min_year:     cars = cars.filter(year__gte=min_year)
        if max_year:     cars = cars.filter(year__lte=max_year)
        if location:     cars = cars.filter(location__icontains=location)

    # Sorting
    sort = request.GET.get('sort', '-created_date')
    sort_map = {
        'price_asc': 'price', 'price_desc': '-price',
        'year_desc': '-year', 'year_asc': 'year',
        'newest': '-created_date',
    }
    cars = cars.order_by(sort_map.get(sort, '-created_date'))

    paginator = Paginator(cars, 9)
    page      = request.GET.get('page')
    cars_page = paginator.get_page(page)

    favorite_ids = []
    if request.user.is_authenticated:
        favorite_ids = Favorite.objects.filter(user=request.user).values_list('car_id', flat=True)

    return render(request, 'cars/list.html', {
        'cars':         cars_page,
        'form':         form,
        'total':        paginator.count,
        'sort':         sort,
        'favorite_ids': list(favorite_ids),
    })


def car_detail(request, pk):
    car           = get_object_or_404(Car, pk=pk, is_available=True)
    gallery       = car.images.all()
    reviews       = car.reviews.all()
    related_cars  = Car.objects.filter(brand=car.brand, is_available=True).exclude(pk=pk)[:4]
    review_form   = ReviewForm()
    inquiry_form  = InquiryForm(initial={
        'name':  request.user.get_full_name() if request.user.is_authenticated else '',
        'email': request.user.email if request.user.is_authenticated else '',
    })

    is_favorite    = False
    user_reviewed  = False
    if request.user.is_authenticated:
        is_favorite   = Favorite.objects.filter(user=request.user, car=car).exists()
        user_reviewed = Review.objects.filter(user=request.user, car=car).exists()

    # Post review
    if request.method == 'POST' and 'submit_review' in request.POST:
        if not request.user.is_authenticated:
            messages.error(request, 'Please log in to leave a review.')
            return redirect('login')
        if user_reviewed:
            messages.error(request, 'You have already reviewed this car.')
        else:
            review_form = ReviewForm(request.POST)
            if review_form.is_valid():
                r = review_form.save(commit=False)
                r.user = request.user
                r.car  = car
                r.save()
                messages.success(request, 'Review submitted!')
                return redirect('car_detail', pk=pk)

    # Post inquiry
    if request.method == 'POST' and 'submit_inquiry' in request.POST:
        inquiry_form = InquiryForm(request.POST)
        if inquiry_form.is_valid():
            inq = inquiry_form.save(commit=False)
            inq.car = car
            if request.user.is_authenticated:
                inq.user = request.user
            inq.save()
            messages.success(request, 'Your inquiry has been sent!')
            return redirect('car_detail', pk=pk)

    return render(request, 'cars/detail.html', {
        'car':           car,
        'gallery':       gallery,
        'reviews':       reviews,
        'related_cars':  related_cars,
        'review_form':   review_form,
        'inquiry_form':  inquiry_form,
        'is_favorite':   is_favorite,
        'user_reviewed': user_reviewed,
    })


# ─── Favorites ───────────────────────────────────────────────────────────────

@login_required
def toggle_favorite(request, pk):
    car = get_object_or_404(Car, pk=pk)
    fav, created = Favorite.objects.get_or_create(user=request.user, car=car)
    if not created:
        fav.delete()
        is_fav = False
        msg    = 'Removed from wishlist.'
    else:
        is_fav = True
        msg    = 'Added to wishlist!'

    if request.headers.get('x-requested-with') == 'XMLHttpRequest':
        return JsonResponse({'is_favorite': is_fav, 'message': msg})
    messages.info(request, msg)
    return redirect(request.META.get('HTTP_REFERER', 'car_list'))


@login_required
def favorites(request):
    fav_list = Favorite.objects.filter(user=request.user).select_related('car')
    return render(request, 'cars/favorites.html', {'favorites': fav_list})


# ─── Auth ────────────────────────────────────────────────────────────────────

def register(request):
    if request.user.is_authenticated:
        return redirect('home')
    if request.method == 'POST':
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, f'Welcome, {user.first_name}! Account created successfully.')
            return redirect('home')
    else:
        form = RegisterForm()
    return render(request, 'accounts/register.html', {'form': form})


def user_login(request):
    if request.user.is_authenticated:
        return redirect('home')
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user     = authenticate(request, username=username, password=password)
        if user:
            login(request, user)
            messages.success(request, f'Welcome back, {user.first_name or user.username}!')
            return redirect(request.GET.get('next', 'home'))
        else:
            messages.error(request, 'Invalid username or password.')
    return render(request, 'accounts/login.html')


@login_required
def user_logout(request):
    logout(request)
    messages.info(request, 'You have been logged out.')
    return redirect('home')


@login_required
def profile(request):
    my_inquiries = Inquiry.objects.filter(user=request.user)
    my_reviews   = Review.objects.filter(user=request.user).select_related('car')
    my_favorites = Favorite.objects.filter(user=request.user).select_related('car')
    return render(request, 'accounts/profile.html', {
        'my_inquiries': my_inquiries,
        'my_reviews':   my_reviews,
        'my_favorites': my_favorites,
    })


# ─── Admin Dashboard ─────────────────────────────────────────────────────────

@login_required
def dashboard(request):
    if not request.user.is_staff:
        messages.error(request, 'Access denied. Staff only.')
        return redirect('home')

    total_cars      = Car.objects.count()
    available_cars  = Car.objects.filter(is_available=True).count()
    total_users     = __import__('django.contrib.auth', fromlist=['models']).models.User.objects.count()
    total_inquiries = Inquiry.objects.count()
    open_inquiries  = Inquiry.objects.filter(is_resolved=False).count()
    total_contacts  = Contact.objects.count()
    unread_contacts = Contact.objects.filter(is_read=False).count()
    total_reviews   = Review.objects.count()
    total_favorites = Favorite.objects.count()

    recent_inquiries = Inquiry.objects.select_related('car').order_by('-created_date')[:5]
    recent_contacts  = Contact.objects.order_by('-created_date')[:5]
    recent_cars      = Car.objects.order_by('-created_date')[:5]

    brand_stats   = Car.objects.values('brand').annotate(count=Count('id')).order_by('-count')[:8]
    type_stats    = Car.objects.values('car_type').annotate(count=Count('id')).order_by('-count')
    popular_cars  = Car.objects.annotate(fav_count=Count('favorited_by')).order_by('-fav_count')[:5]
    top_reviewed  = Car.objects.annotate(rev_count=Count('reviews'), avg_rating=Avg('reviews__rating')).order_by('-rev_count')[:5]

    return render(request, 'dashboard/index.html', {
        'total_cars':       total_cars,
        'available_cars':   available_cars,
        'total_users':      total_users,
        'total_inquiries':  total_inquiries,
        'open_inquiries':   open_inquiries,
        'total_contacts':   total_contacts,
        'unread_contacts':  unread_contacts,
        'total_reviews':    total_reviews,
        'total_favorites':  total_favorites,
        'recent_inquiries': recent_inquiries,
        'recent_contacts':  recent_contacts,
        'recent_cars':      recent_cars,
        'brand_stats':      brand_stats,
        'type_stats':       type_stats,
        'popular_cars':     popular_cars,
        'top_reviewed':     top_reviewed,
    })
