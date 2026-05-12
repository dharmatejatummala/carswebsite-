from django.contrib import admin
from django.utils.html import format_html
from .models import Car, CarImage, Favorite, Review, Inquiry, Contact, Team


class CarImageInline(admin.TabularInline):
    model  = CarImage
    extra  = 3
    fields = ['image', 'caption']


@admin.register(Car)
class CarAdmin(admin.ModelAdmin):
    list_display   = ['title', 'brand', 'year', 'price', 'condition', 'is_featured', 'is_available', 'created_date']
    list_filter    = ['brand', 'car_type', 'condition', 'fuel_type', 'transmission', 'is_featured', 'is_available']
    search_fields  = ['title', 'brand', 'model', 'location']
    list_editable  = ['is_featured', 'is_available']
    inlines        = [CarImageInline]
    readonly_fields = ['created_date', 'updated_date']
    fieldsets = (
        ('Basic Info', {'fields': ('title', 'brand', 'model', 'year', 'price', 'condition')}),
        ('Details',    {'fields': ('car_type', 'fuel_type', 'transmission', 'mileage', 'engine', 'color', 'doors', 'seats')}),
        ('Location & Description', {'fields': ('location', 'description')}),
        ('Media',      {'fields': ('featured_image',)}),
        ('Status',     {'fields': ('is_featured', 'is_available', 'seller')}),
        ('Timestamps', {'fields': ('created_date', 'updated_date'), 'classes': ('collapse',)}),
    )


@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display  = ['user', 'car', 'rating', 'created_date']
    list_filter   = ['rating']
    search_fields = ['user__username', 'car__title']


@admin.register(Inquiry)
class InquiryAdmin(admin.ModelAdmin):
    list_display  = ['name', 'car', 'inquiry_type', 'preferred_date', 'is_resolved', 'created_date']
    list_filter   = ['inquiry_type', 'is_resolved']
    list_editable = ['is_resolved']
    search_fields = ['name', 'email', 'car__title']


@admin.register(Contact)
class ContactAdmin(admin.ModelAdmin):
    list_display  = ['name', 'email', 'subject', 'is_read', 'created_date']
    list_editable = ['is_read']
    search_fields = ['name', 'email', 'subject']


@admin.register(Favorite)
class FavoriteAdmin(admin.ModelAdmin):
    list_display = ['user', 'car', 'created_date']


@admin.register(Team)
class TeamAdmin(admin.ModelAdmin):
    list_display = ['first_name', 'last_name', 'designation']


admin.site.site_header = 'CarZone Admin'
admin.site.site_title  = 'CarZone'
admin.site.index_title = 'Dashboard'
