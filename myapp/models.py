from django.db import models
from django.contrib.auth.models import User
from django.core.validators import MinValueValidator, MaxValueValidator

BRAND_CHOICES = [
    ('Audi','Audi'),('BMW','BMW'),('Ford','Ford'),('Honda','Honda'),
    ('Hyundai','Hyundai'),('Kia','Kia'),('Lamborghini','Lamborghini'),
    ('Lexus','Lexus'),('Mercedes','Mercedes'),('Nissan','Nissan'),
    ('Porsche','Porsche'),('Subaru','Subaru'),('Tesla','Tesla'),
    ('Toyota','Toyota'),('Volkswagen','Volkswagen'),('Other','Other'),
]
CAR_TYPE_CHOICES = [
    ('Sedan','Sedan'),('SUV','SUV'),('Hatchback','Hatchback'),
    ('Pickup Truck','Pickup Truck'),('Sports','Sports'),
    ('Convertible','Convertible'),('Minivan','Minivan'),('Coupe','Coupe'),
]
FUEL_CHOICES = [
    ('Petrol','Petrol'),('Diesel','Diesel'),('Electric','Electric'),
    ('Hybrid','Hybrid'),('LPG','LPG'),
]
TRANSMISSION_CHOICES = [
    ('Automatic','Automatic'),('Manual','Manual'),('Semi-Automatic','Semi-Automatic'),
]
CONDITION_CHOICES = [
    ('New','New'),('Used','Used'),('Certified Pre-Owned','Certified Pre-Owned'),
]


class Car(models.Model):
    title         = models.CharField(max_length=255)
    brand         = models.CharField(max_length=100, choices=BRAND_CHOICES)
    model         = models.CharField(max_length=100)
    year          = models.IntegerField()
    price         = models.DecimalField(max_digits=12, decimal_places=2)
    car_type      = models.CharField(max_length=50, choices=CAR_TYPE_CHOICES)
    condition     = models.CharField(max_length=50, choices=CONDITION_CHOICES, default='Used')
    fuel_type     = models.CharField(max_length=50, choices=FUEL_CHOICES, default='Petrol')
    transmission  = models.CharField(max_length=50, choices=TRANSMISSION_CHOICES, default='Automatic')
    mileage       = models.IntegerField(default=0)
    engine        = models.CharField(max_length=100, blank=True)
    color         = models.CharField(max_length=50, blank=True)
    doors         = models.IntegerField(default=4)
    seats         = models.IntegerField(default=5)
    location      = models.CharField(max_length=255, blank=True)
    description   = models.TextField(blank=True)
    featured_image = models.ImageField(upload_to='cars/%Y/%m/%d/', blank=True, null=True)
    is_featured   = models.BooleanField(default=False)
    is_available  = models.BooleanField(default=True)
    seller        = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='cars')
    created_date  = models.DateTimeField(auto_now_add=True)
    updated_date  = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_date']

    def __str__(self):
        return f'{self.year} {self.brand} {self.model}'

    def average_rating(self):
        reviews = self.reviews.all()
        if reviews.exists():
            return round(sum(r.rating for r in reviews) / reviews.count(), 1)
        return 0

    def review_count(self):
        return self.reviews.count()


class CarImage(models.Model):
    car     = models.ForeignKey(Car, on_delete=models.CASCADE, related_name='images')
    image   = models.ImageField(upload_to='cars/gallery/%Y/%m/%d/')
    caption = models.CharField(max_length=200, blank=True)

    def __str__(self):
        return f'Image for {self.car}'


class Favorite(models.Model):
    user         = models.ForeignKey(User, on_delete=models.CASCADE, related_name='favorites')
    car          = models.ForeignKey(Car, on_delete=models.CASCADE, related_name='favorited_by')
    created_date = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('user', 'car')

    def __str__(self):
        return f'{self.user.username} - {self.car}'


class Review(models.Model):
    car          = models.ForeignKey(Car, on_delete=models.CASCADE, related_name='reviews')
    user         = models.ForeignKey(User, on_delete=models.CASCADE, related_name='reviews')
    rating       = models.IntegerField(validators=[MinValueValidator(1), MaxValueValidator(5)])
    comment      = models.TextField()
    created_date = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('user', 'car')
        ordering = ['-created_date']

    def __str__(self):
        return f'{self.user.username} rated {self.car} - {self.rating} stars'


INQUIRY_TYPE_CHOICES = [
    ('general','General Inquiry'),
    ('test_drive','Test Drive Booking'),
]

class Inquiry(models.Model):
    car            = models.ForeignKey(Car, on_delete=models.CASCADE, related_name='inquiries')
    user           = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    name           = models.CharField(max_length=255)
    email          = models.EmailField()
    phone          = models.CharField(max_length=20, blank=True)
    inquiry_type   = models.CharField(max_length=20, choices=INQUIRY_TYPE_CHOICES, default='general')
    preferred_date = models.DateField(null=True, blank=True)
    message        = models.TextField()
    is_resolved    = models.BooleanField(default=False)
    created_date   = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_date']
        verbose_name_plural = 'Inquiries'

    def __str__(self):
        return f'{self.name} - {self.inquiry_type} for {self.car}'


class Contact(models.Model):
    name         = models.CharField(max_length=255)
    email        = models.EmailField()
    subject      = models.CharField(max_length=255)
    phone        = models.CharField(max_length=20, blank=True)
    message      = models.TextField()
    is_read      = models.BooleanField(default=False)
    created_date = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_date']

    def __str__(self):
        return f'{self.name} - {self.subject}'


class Team(models.Model):
    first_name       = models.CharField(max_length=255)
    last_name        = models.CharField(max_length=255)
    designation      = models.CharField(max_length=255)
    photo            = models.ImageField(upload_to='photos/%y/%m/%d/', blank=True, null=True)
    facebook_link    = models.URLField(max_length=100, blank=True)
    twitter_link     = models.URLField(max_length=100, blank=True)
    google_plus_link = models.URLField(max_length=100, blank=True)
    created_date     = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.first_name
