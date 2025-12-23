from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import AuthenticationForm, UserCreationForm
from django.contrib.auth.models import User
from django.shortcuts import get_object_or_404, redirect, render
from django.core.paginator import Paginator
from django.views.decorators.http import require_POST
from django.db import models


def login_view(request):
    if request.user.is_authenticated:
        return redirect('home')
    form = AuthenticationForm(request, data=request.POST or None)
    if request.method == 'POST' and form.is_valid():
        user = form.get_user()
        login(request, user)
        return redirect('home')
    return render(request, 'auth/login.html', {'form': form})


def signup_view(request):
    if request.user.is_authenticated:
        return redirect('home')
    form = UserCreationForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        user = form.save()
        login(request, user)
        return redirect('home')
    return render(request, 'auth/signup.html', {'form': form})


def logout_view(request):
    logout(request)
    return redirect('login')


@login_required
def home(request):
    from .models import Post
    posts = Post.objects.select_related('author').order_by('-created_at')
    paginator = Paginator(posts, 10)
    page_obj = paginator.get_page(request.GET.get('page'))
    return render(request, 'home.html', {'page_obj': page_obj})


@login_required
def post_create(request):
    from .models import Post
    from fraud.views import auto_analyze_post
    if request.method == 'POST':
        image = request.FILES.get('image')
        caption = request.POST.get('caption', '')
        if image:
            post = Post.objects.create(author=request.user, image=image, caption=caption)
            # Automatically analyze for fraud
            score, label = auto_analyze_post(post)
            if label != 'safe':
                messages.warning(request, f'Post created but flagged as {label} risk (score: {score:.2f})')
            else:
                messages.success(request, 'Post created')
            return redirect('home')
        messages.error(request, 'Image is required')
    return render(request, 'post_create.html')


@login_required
def reels(request):
    from .models import Reel
    reels_qs = Reel.objects.select_related('author').order_by('-created_at')
    return render(request, 'reels.html', {'reels': reels_qs})


@login_required
def messages_view(request):
    from .models import Message, User
    partner_username = request.GET.get('u')
    threads = Message.get_user_threads(request.user)
    chat_with = None
    chat_messages = []
    if partner_username:
        # normalize input like "@kumar" to "kumar"
        normalized = partner_username.lstrip('@').strip()
        try:
            chat_with = User.objects.get(username=normalized)
        except User.DoesNotExist:
            messages.error(request, f"User '@{normalized}' not found")
            chat_with = None
        if chat_with:
            chat_messages = Message.objects.filter(
            (models.Q(sender=request.user, recipient=chat_with) |
             models.Q(sender=chat_with, recipient=request.user))
        ).order_by('created_at')
    return render(request, 'messages.html', {
        'threads': threads,
        'chat_with': chat_with,
        'chat_messages': chat_messages,
    })


@login_required
def profile(request, username):
    from .models import Post, Follow
    from fraud.views import analyze_user_account
    profile_user = get_object_or_404(User, username=username)
    posts = Post.objects.filter(author=profile_user).order_by('-created_at')
    is_self = profile_user == request.user
    is_following = False
    if request.user.is_authenticated and not is_self:
        is_following = Follow.objects.filter(follower=request.user, following=profile_user).exists()
    followers_count = Follow.objects.filter(following=profile_user).count()
    following_count = Follow.objects.filter(follower=profile_user).count()
    
    # Analyze user account for fraud
    account_analysis = analyze_user_account(profile_user)
    
    return render(request, 'profile.html', {
        'profile_user': profile_user,
        'posts': posts,
        'is_self': is_self,
        'is_following': is_following,
        'followers_count': followers_count,
        'following_count': following_count,
        'account_analysis': account_analysis,
    })


@login_required
@require_POST
def follow_toggle(request, username):
    from .models import Follow
    target = get_object_or_404(User, username=username)
    if target == request.user:
        return redirect('profile', username=target.username)
    obj, created = Follow.objects.get_or_create(follower=request.user, following=target)
    if not created:
        obj.delete()
    return redirect('profile', username=target.username)


@login_required
@require_POST
def send_message(request):
    from .models import Message
    to_username = request.POST.get('to')
    body = request.POST.get('body', '').strip()
    recipient = get_object_or_404(User, username=to_username)
    if body:
        Message.objects.create(sender=request.user, recipient=recipient, body=body)
    return redirect(f"/messages/?u={recipient.username}")
