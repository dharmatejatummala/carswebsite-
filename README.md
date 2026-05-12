# CarZone — Advanced Django Car Selling Website

## New Features Added
- ✅ Car Listings with full CRUD + detail page
- ✅ Advanced Search & Filter (brand, price, year, type, fuel, transmission, location)
- ✅ User Authentication (register, login, logout, profile)
- ✅ Contact Form (saved to DB)
- ✅ Favorites / Wishlist (AJAX toggle)
- ✅ Reviews & Ratings (1–5 stars, one per user per car)
- ✅ Car Inquiry + Test Drive Booking
- ✅ Admin Dashboard with stats, charts, recent activity
- ✅ Image Gallery per car (multiple images)
- ✅ SQLite database (no setup needed)

## Quick Start

```bash
# 1. Install dependencies
pip install django pillow

# 2. Apply migrations
python manage.py migrate

# 3. Create a superuser (for admin + dashboard)
python manage.py createsuperuser

# 4. Run the server
python manage.py runserver
```

## Pages & URLs
| URL | Description |
|-----|-------------|
| `/` | Homepage with featured & recent cars |
| `/cars/` | Browse + filter all cars |
| `/cars/<id>/` | Car detail with gallery, reviews, inquiry |
| `/cars/<id>/favorite/` | Toggle wishlist |
| `/wishlist/` | Your saved cars |
| `/register/` | Create account |
| `/login/` | Login |
| `/profile/` | Your inquiries, reviews, wishlist |
| `/dashboard/` | Staff-only stats dashboard |
| `/admin/` | Django admin panel |
| `/contact/` | Contact form |

## Adding Cars (Admin)
1. Go to `/admin/` → login with superuser
2. Click **Cars → Add Car**
3. Fill details and upload images
4. Use the **CarImage** inline to add gallery photos
5. Check **Is Featured** to show on homepage

## Making a User Staff (for Dashboard)
In `/admin/auth/user/` → edit user → check **Staff status**
