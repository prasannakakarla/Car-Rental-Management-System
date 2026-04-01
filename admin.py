from django.contrib import admin
from .models import Bookingform
from .models import  ContactMessage, Car

# Register your models her

class CarAdmin(admin.ModelAdmin):
    list_display = ('name', 'model', 'price', 'rating', 'host')
    search_fields = ('name', 'model', 'host')

admin.site.register(Car, CarAdmin)

class ContactMessageAdmin(admin.ModelAdmin):
    list_display = ('fullname', 'email', 'subject','message')  # show in list
    search_fields = ('full_name', 'email', 'subject')              # search bar
    list_filter = ('created_at',)                                  # filter by date
    ordering = ('-created_at',)                                    # latest first

admin.site.register(ContactMessage, ContactMessageAdmin)

@admin.register(Bookingform)
class BookingformAdmin(admin.ModelAdmin):
    list_display = ("id", "name", "car",  "pickup_time",  "dropoff_time", "email", "phone")
    list_filter = ("car", "pickup_time", "dropoff_time")
    search_fields = ("name", "email", "phone", "car__name")


