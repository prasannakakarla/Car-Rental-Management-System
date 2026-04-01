from django.shortcuts import render, get_object_or_404, redirect
from django.contrib import messages
from django.contrib.auth import authenticate, login as auth_login, logout
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib.auth.models import User
from django.utils.dateparse import parse_datetime
from datetime import datetime

from .forms import SignupForm, LoginForm, ContactForm, CarForm
from .models import Car, Bookingform, Payment

# -------------------------------
# Helper functions
# -------------------------------
def is_admin(user):
    return user.is_staff or user.is_superuser

# -------------------------------
# Public Views
# -------------------------------
def home_view(request):
    return render(request, 'carrentalapp/home.html')

def loginhome_view(request):
    return render(request, 'carrentalapp/loginhome.html')

def user_logout(request):
    logout(request)
    return redirect("home")

def signup_view(request):
    if request.method == "POST":
        form = SignupForm(request.POST)
        if form.is_valid():
            user = form.save(commit=False)
            password = form.cleaned_data["password"]
            user.set_password(password)
            user.save()
            auth_login(request, user)
            return redirect("home")
    else:
        form = SignupForm()
    return render(request, "carrentalapp/signup.html", {"form": form})

def user_login(request):
    if request.user.is_authenticated:
        return redirect("loginhome")
    
    form = LoginForm()
    if request.method == "POST":
        username = request.POST.get("username")
        password = request.POST.get("password")
        user = authenticate(request, username=username, password=password)
        if user:
            auth_login(request, user)
            return redirect("loginhome")
        else:
            messages.error(request, "Invalid username or password.")
    return render(request, "carrentalapp/message.html", {"form": form})

def contact(request):
    if request.method == 'POST':
        form = ContactForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Your message has been sent successfully!")
            return redirect('contact')
    else:
        form = ContactForm()
    return render(request, 'carrentalapp/contact.html', {'form': form})

# -------------------------------
# Admin Views
# -------------------------------
@login_required
@user_passes_test(is_admin)
def admin_dashboard(request):
    cars = Car.objects.all()
    hosts = User.objects.all()
    return render(request, 'carrentalapp/admin_dashboard.html', {'cars': cars, 'hosts': hosts})

# -------------------------------
# Car Views
# -------------------------------
def car_list(request):
    cars = Car.objects.all()
    return render(request, 'carrentalapp/car_list.html', {'cars': cars})

def car_detail(request, car_id):
    car = get_object_or_404(Car, id=car_id)
    return render(request, "carrentalapp/cardetails.html", {"car": car})

def add_car(request):
    if request.method == 'POST':
        form = CarForm(request.POST, request.FILES)
        if form.is_valid():
            form.save()
            return redirect('car_list')
    else:
        form = CarForm()
    return render(request, 'carrentalapp/add_car.html', {'form': form})

def edit_car(request, pk):
    car = get_object_or_404(Car, pk=pk)
    if request.method == 'POST':
        form = CarForm(request.POST, request.FILES, instance=car)
        if form.is_valid():
            form.save()
            return redirect('car_list')
    else:
        form = CarForm(instance=car)
    return render(request, 'carrentalapp/edit_car.html', {'form': form})

def delete_car(request, pk):
    car = get_object_or_404(Car, pk=pk)
    if request.method == 'POST':
        car.delete()
        return redirect('car_list')
    return render(request, 'carrentalapp/delete_car.html', {'car': car})

# -------------------------------
# Browse Cars with Filters
# -------------------------------
def browse_cars(request):
    cars = Car.objects.all()
    brands = Car.objects.values_list("brand", flat=True).distinct()

    brand = request.GET.get("brand")
    if brand and brand != "all":
        cars = cars.filter(brand=brand)

    min_price = request.GET.get("min_price")
    if min_price:
        cars = cars.filter(price__gte=min_price)

    max_price = request.GET.get("max_price")
    if max_price:
        cars = cars.filter(price__lte=max_price)

    min_rating = request.GET.get("min_rating")
    if min_rating:
        cars = cars.filter(rating__gte=min_rating)

    start_date = request.GET.get("start_date")
    end_date = request.GET.get("end_date")
    if start_date and end_date:
        cars = cars.filter(available_from__lte=start_date, available_to__gte=end_date)

    return render(request, "carrentalapp/browse_cars.html", {
        "cars": cars,
        "brands": brands
    })

# -------------------------------
# Booking Views
# -------------------------------
@login_required
def bookingform_view(request, car_id):
    car = get_object_or_404(Car, id=car_id)
    
    if request.method == "POST":
        name = request.POST.get("name")
        email = request.POST.get("email")
        phone = request.POST.get("phone")
        rental_type = request.POST.get("rental_type")
        pickup_time_str = request.POST.get("pickup_time")
        dropoff_time_str = request.POST.get("dropoff_time")

        if not all([name, email, phone, rental_type, pickup_time_str, dropoff_time_str]):
            messages.error(request, "Please fill all required fields.")
            return redirect('bookingform', car.id)

        pickup_time = parse_datetime(pickup_time_str) or datetime.fromisoformat(pickup_time_str)
        dropoff_time = parse_datetime(dropoff_time_str) or datetime.fromisoformat(dropoff_time_str)

        if pickup_time >= dropoff_time:
            messages.error(request, "Dropoff time must be after pickup time.")
            return redirect('bookingform', car.id)

        overlapping_bookings = Bookingform.objects.filter(
            car=car,
            pickup_time__lt=dropoff_time,
            dropoff_time__gt=pickup_time
        )
        if overlapping_bookings.exists():
            messages.error(request, "Sorry, the car is unavailable for the selected time.")
            return redirect('bookingform', car.id)

        # Duration and total cost
        if rental_type == "hourly":
            duration = (dropoff_time - pickup_time).total_seconds() / 3600
        else:
            duration = (dropoff_time - pickup_time).days + 1
        total_cost = duration * car.price

        booking = Bookingform.objects.create(
            user=request.user,
            car=car,
            name=name,
            email=email,
            phone=phone,
            rental_type=rental_type,
            pickup_time=pickup_time,
            dropoff_time=dropoff_time,
            total_cost=total_cost
        )

        return redirect('payment', booking_id=booking.id)

    return render(request, "carrentalapp/bookingform.html", {"car": car})

# -------------------------------
# Payment Views
# -------------------------------
@login_required
def payment_view(request, booking_id):
    booking = get_object_or_404(Bookingform, id=booking_id)
    car = booking.car

    if booking.rental_type == "hourly":
        duration = (booking.dropoff_time - booking.pickup_time).total_seconds() / 3600
    else:
        duration = (booking.dropoff_time - booking.pickup_time).days + 1

    if request.method == "POST":
        method = request.POST.get("method", "card")
        payment = Payment.objects.create(
            user=request.user,
            booking=booking,
            order_number=f"ORD{booking.id}{car.id}",
            amount=booking.total_cost,
            method=method,
            status="Success"
        )
        return redirect("payment_success", payment_id=payment.id)

    class DummyPayment:
        def __init__(self, booking, user):
            self.booking = booking
            self.user = user
            self.amount = booking.total_cost
            self.order_number = f"ORD{booking.id}{booking.car.id}"
            self.created_at = datetime.now()

    payment = DummyPayment(booking=booking, user=request.user)
    return render(request, "carrentalapp/payment.html", {"payment": payment, "duration": duration})

@login_required
def payment_success_view(request, payment_id):
    payment = get_object_or_404(Payment, id=payment_id)
    booking = payment.booking
    car = booking.car

    if payment.status != "Success":
        payment.status = "Success"
        payment.save()

    if booking.rental_type == "hourly":
        duration = (booking.dropoff_time - booking.pickup_time).total_seconds() / 3600
    else:
        duration = (booking.dropoff_time - booking.pickup_time).days + 1

    context = {
        "payment": payment,
        "booking": booking,
        "car": car,
        "total_cost": booking.total_cost,
        "order_number": payment.order_number,
        "receipt_date": payment.created_at,
        "user": request.user,
        "pickup_location": getattr(booking, "pickup_location", "Default Pickup"),
        "dropoff_location": getattr(booking, "dropoff_location", "Default Dropoff"),
        "duration": duration,
        "rental_type": booking.rental_type
    }

    return render(request, "carrentalapp/payment_success.html", context)

@login_required
def booking_confirmation_view(request, booking_id):
    """
    Renders the booking confirmation page with all booking details.
    """
    booking = get_object_or_404(Bookingform, id=booking_id, user=request.user)
    car = booking.car

    # Calculate duration
    if booking.rental_type == "hourly":
        duration = (booking.dropoff_time - booking.pickup_time).total_seconds() / 3600
        duration_text = f"{duration:.1f} hr"
    else:
        duration = (booking.dropoff_time - booking.pickup_time).days + 1
        duration_text = f"{duration} day(s)"

    # Context for template
    context = {
        "booking": booking,
        "car": car,
        "order_number": f"ORD{booking.id}{car.id}",
        "rental_type": booking.rental_type,
        "duration": duration_text,
        "total_cost": booking.total_cost,
        "pickup_time": booking.pickup_time,   # <-- show this in template
        "dropoff_time": booking.dropoff_time, # <-- show this in template
    }

    return render(request, "carrentalapp/booking_confirm.html", context)
