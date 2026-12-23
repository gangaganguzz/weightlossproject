from datetime import datetime

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.models import User
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.utils import timezone

from .models import Weight
from django.contrib.auth import update_session_auth_hash
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError


# Home Page
def home(request):
    return render(request, 'home.html')


# Signup
def signup(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        email = request.POST.get('email')
        password = request.POST.get('password')
        confirm_password = request.POST.get('confirm_password')

        if password != confirm_password:
            messages.error(request, 'Passwords do not match!')
            return redirect('signup')

        if User.objects.filter(username=username).exists():
            messages.error(request, 'Username already exists!')
            return redirect('signup')

        User.objects.create_user(
            username=username,
            email=email,
            password=password
        )

        messages.success(request, 'Account created successfully!')
        return redirect('login')

    return render(request, 'signup.html')


# Login
def user_login(request):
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
            return redirect('weight_list')

        else:
            messages.error(request, 'Invalid username or password!')

    return render(request, 'login.html')


# Logout
def user_logout(request):
    logout(request)
    return redirect('login')


# Weight List with Pagination
@login_required(login_url='login')
def weight_list(request):
    weights = Weight.objects.filter(
        user=request.user
    ).order_by('-date', '-added_at')

    paginator = Paginator(weights, 5)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    return render(request, 'weight_list.html', {
        'page_obj': page_obj
    })


# Add Weight
@login_required(login_url='login')
def add_weight(request):
    if request.method == 'POST':
        weight_value = request.POST.get('weight')

        try:
            weight_value = float(weight_value)

            if weight_value <= 0:
                messages.error(request, 'Enter a valid weight!')
                return redirect('add_weight')

        except (ValueError, TypeError):
            messages.error(request, 'Enter a valid weight!')
            return redirect('add_weight')

        today = timezone.localdate()

        if Weight.objects.filter(
            user=request.user,
            date=today
        ).exists():

            messages.error(
                request,
                'You have already added your weight today!'
            )
            return redirect('add_weight')

        Weight.objects.create(
            user=request.user,
            weight=weight_value
        )

        messages.success(request, 'Weight added successfully!')
        return redirect('weight_list')

    return render(request, 'add_weight.html')


# Edit Weight
@login_required(login_url='login')
def edit_weight(request, id):
    weight = get_object_or_404(
        Weight,
        id=id,
        user=request.user
    )

    if request.method == 'POST':
        weight_value = request.POST.get('weight')

        try:
            weight_value = float(weight_value)

            if weight_value <= 0:
                raise ValueError

            weight.weight = weight_value
            weight.save()

            messages.success(
                request,
                'Weight updated successfully!'
            )

            return redirect('weight_list')

        except (ValueError, TypeError):
            messages.error(request, 'Enter a valid weight!')

    return render(request, 'edit_weight.html', {
        'weight': weight
    })


# Delete Weight
@login_required(login_url='login')
def delete_weight(request, id):
    weight = get_object_or_404(
        Weight,
        id=id,
        user=request.user
    )

    if request.method == 'POST':
        weight.delete()

        messages.success(
            request,
            'Weight deleted successfully!'
        )

    return redirect('weight_list')


# Calculate Weight Change
@login_required(login_url='login')
def weight_loss(request):
    result = None
    start_date = None
    end_date = None

    if request.method == 'POST':
        start_date = request.POST.get('start_date')
        end_date = request.POST.get('end_date')

        if start_date and end_date:

            start = datetime.strptime(
                start_date,
                '%Y-%m-%d'
            ).date()

            end = datetime.strptime(
                end_date,
                '%Y-%m-%d'
            ).date()

            if start > end:
                messages.error(
                    request,
                    'Start date must be before end date!'
                )

            else:
                weights = Weight.objects.filter(
                    user=request.user,
                    date__range=[start, end]
                ).order_by('date')

                if weights.count() >= 2:

                    first_weight = weights.first().weight
                    last_weight = weights.last().weight

                    difference = first_weight - last_weight

                    if difference > 0:
                        result = f'You lost {difference:.2f} kg'

                    elif difference < 0:
                        result = f'You gained {abs(difference):.2f} kg'

                    else:
                        result = 'Your weight remains the same!'

                elif weights.count() == 1:
                    result = 'Only one weight record found in this date range.'

                else:
                    result = 'No weight records found in this date range.'

    return render(request, 'weight_loss.html', {
        'result': result,
        'start_date': start_date,
        'end_date': end_date
    })

# User Profile
@login_required(login_url='login')
def profile(request):
    return render(request, 'profile.html', {
        'profile_user': request.user
    })


@login_required(login_url='login')
def edit_profile(request):

    if request.method == 'POST':
        first_name = request.POST.get('first_name', '').strip()
        last_name = request.POST.get('last_name', '').strip()
        email = request.POST.get('email', '').strip()

        if not first_name or not email:
            messages.error(request, 'First name and email are required!')
            return redirect('edit_profile')

        if User.objects.filter(email=email).exclude(
            id=request.user.id
        ).exists():
            messages.error(request, 'Email already exists!')
            return redirect('edit_profile')

        request.user.first_name = first_name
        request.user.last_name = last_name
        request.user.email = email
        request.user.save()

        messages.success(request, 'Profile updated successfully!')
        return redirect('profile')

    return render(request, 'edit_profile.html', {
        'profile_user': request.user
    })

@login_required(login_url='login')
def change_password(request):

    if request.method == 'POST':
        current_password = request.POST.get('current_password')
        new_password = request.POST.get('new_password')
        confirm_password = request.POST.get('confirm_password')

        if not request.user.check_password(current_password):
            messages.error(request, 'Current password is incorrect!')
            return redirect('change_password')

        if new_password != confirm_password:
            messages.error(request, 'Passwords do not match!')
            return redirect('change_password')

        try:
            validate_password(new_password, request.user)
        except ValidationError as error:
            for message in error.messages:
                messages.error(request, message)
            return redirect('change_password')

        request.user.set_password(new_password)
        request.user.save()

        update_session_auth_hash(request, request.user)

        messages.success(request, 'Password changed successfully!')
        return redirect('profile')

    return render(request, 'change_password.html')