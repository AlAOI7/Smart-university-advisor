        # accounts/views.py

from django.shortcuts import render, redirect
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from .forms import UserRegisterForm, UserUpdateForm, ProfileUpdateForm

def register(request):
    """
    View to register a new user.
    """
    if request.method == 'POST':
        form = UserRegisterForm(request.POST)
        if form.is_valid():
            form.save()
            username = form.cleaned_data.get('username')
            # Your account has been created! You can now log in.
            messages.success(request, f'Your account has been created! You can now log in.')
            return redirect('login')
    else:
        form = UserRegisterForm()
    return render(request, 'accounts/register.html', {'form': form})

@login_required
def profile(request):
    """
    View to display and update user profile.
    """
    if request.method == 'POST':
        u_form = UserUpdateForm(request.POST, instance=request.user)
        p_form = ProfileUpdateForm(request.POST, request.FILES, instance=request.user.profile)
        
        if u_form.is_valid() and p_form.is_valid():
            u_form.save()
            p_form.save()
            messages.success(request, 'Your profile has been updated!')
            return redirect('accounts:profile')
    else:
        u_form = UserUpdateForm(instance=request.user)
        p_form = ProfileUpdateForm(instance=request.user.profile)
    
    # Get user statistics
    from tests.models import TestResult
    from majors.models import UserRecommendation
    from advisor.models import AIConversation
    
    test_results = TestResult.objects.filter(user=request.user).order_by('-created_at')
    recommendations = UserRecommendation.objects.filter(user=request.user).order_by('-match_percentage')[:5]
    conversations = AIConversation.objects.filter(user=request.user).order_by('-updated_at')[:5]
    
    # Calculate statistics
    total_tests = test_results.count()
    total_recommendations = recommendations.count()
    total_conversations = conversations.count()
    
    # Get days since registration
    from datetime import datetime
    days_active = (datetime.now().date() - request.user.date_joined.date()).days
    
    context = {
        'u_form': u_form,
        'p_form': p_form,
        'test_results': test_results,
        'recommendations': recommendations,
        'conversations': conversations,
        'total_tests': total_tests,
        'total_recommendations': total_recommendations,
        'total_conversations': total_conversations,
        'days_active': days_active,
    }
    return render(request, 'accounts/profile.html', context)