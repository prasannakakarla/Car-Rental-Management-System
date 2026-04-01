from django.db import models
from django.contrib.auth.models import User
from django.conf import settings

# -----------------------------
# Car Model
# -----------------------------
class Car(models.Model):
    name = models.CharField(max_length=100)
    model = models.CharField(max_length=100, null=True, blank=True)
    image = models.ImageField(upload_to='cars_list/')
    rating = models.DecimalField(max_digits=3, decimal_places=1, default=0.0)
    delivery = models.CharField(max_length=100, default='No')
    distance = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    price = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    fee = models.CharField(max_length=100, blank=True, null=True)
    host = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        null=True,
        blank=True
    )
    brand = models.CharField(max_length=100)

    def __str__(self):
        return f"{self.name} - {self.model or 'N/A'}"


# -----------------------------
# Booking Form Model
# -----------------------------
class Bookingform(models.Model):
    RENTAL_CHOICES = [
        ('hour', 'Hourly'),
        ('day', 'Daily'),
    ]

    user = models.ForeignKey(User, on_delete=models.CASCADE)
    name = models.CharField(max_length=100)
    phone = models.CharField(max_length=20)
    email = models.EmailField()
    pickup_time = models.DateTimeField()
    dropoff_time = models.DateTimeField()
    car = models.ForeignKey(Car, on_delete=models.CASCADE)
    rental_type = models.CharField(max_length=10, choices=RENTAL_CHOICES, default='day')
    total_cost = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    created_at = models.DateTimeField(auto_now_add=True)
    pickup_location = models.CharField(max_length=200, default="Default Pickup")
    dropoff_location = models.CharField(max_length=200, default="Default Dropoff")

    def __str__(self):
        return f"{self.name} - {self.car.name} ({self.rental_type})"


# -----------------------------
# Contact Message Model
# -----------------------------
class ContactMessage(models.Model):
    fullname = models.CharField(max_length=100)
    email = models.EmailField()
    subject = models.CharField(max_length=200)
    message = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.fullname} - {self.subject}"


# -----------------------------
# Payment Model
# -----------------------------
class Payment(models.Model):
    PAYMENT_CHOICES = [
        ('card', 'Card'),
        ('upi', 'UPI'),
        ('phonepe', 'PhonePe'),
        ('cod', 'Cash on Delivery'),
    ]

    user = models.ForeignKey(User, on_delete=models.CASCADE)
    booking = models.ForeignKey(Bookingform, on_delete=models.CASCADE, related_name="payments")
    order_number = models.CharField(max_length=100)
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    method = models.CharField(max_length=20, choices=PAYMENT_CHOICES)
    status = models.CharField(max_length=20, default="Pending")  # Pending / Success / Failed
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user.username} - {self.method} - ${self.amount}"
