from django.http import JsonResponse, HttpResponseRedirect
from django.views.decorators.http import require_POST
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.urls import reverse
from django.contrib.auth.models import User
from .models import FraudReport
from social.models import Post, Reel


def simple_fraud_score(text: str) -> float:
    risky_keywords = [
        # Financial scams
        'free money', 'crypto', 'bitcoin', 'forex', 'double your', 'guaranteed', 'win big',
        'click link', 'limited time', 'no risk', 'invest now', 'giveaway', 'cash app', 'airdop',
        'investment', 'trading', 'profit', 'earn money', 'make money', 'quick cash',
        'get rich', 'wealth', 'millionaire', 'billionaire', 'passive income',
        
        # Suspicious phrases
        'dm me', 'message me', 'contact me', 'whatsapp', 'telegram', 'follow for follow',
        'like for like', 'comment for comment', 'share for share', 'tag friends',
        'send to 10 people', 'forward this', 'viral', 'trending', 'exclusive',
        
        # Fake engagement
        'fake followers', 'buy followers', 'instagram growth', 'social media marketing',
        'influencer', 'sponsor', 'promotion', 'advertisement', 'paid partnership',
        
        # Suspicious links and actions
        'link in bio', 'swipe up', 'tap link', 'click here', 'download now',
        'register now', 'sign up', 'join now', 'limited offer', 'act now',
        
        # Romance/fake profiles
        'single', 'looking for', 'relationship', 'marriage', 'love', 'soulmate',
        'lonely', 'heartbroken', 'divorced', 'widowed'
    ]
    text_l = (text or '').lower()
    hits = sum(1 for k in risky_keywords if k in text_l)
    return min(1.0, hits / 5.0)  # Adjusted threshold


def label_from_score(score: float) -> str:
    if score >= 0.67:
        return 'high'
    elif score >= 0.34:
        return 'medium'
    return 'safe'


def analyze_user_account(user: User) -> dict:
    """Analyze a user's account for suspicious patterns"""
    score = 0.0
    reasons = []
    
    # Check username patterns
    username = user.username.lower()
    suspicious_patterns = ['bot', 'fake', 'spam', 'scam', 'crypto', 'trader', 'investor']
    if any(pattern in username for pattern in suspicious_patterns):
        score += 0.3
        reasons.append("Suspicious username pattern")
    
    # Check if user has very few posts but many followers (potential fake account)
    posts_count = user.posts.count()
    followers_count = user.followers.count()
    
    if posts_count < 5 and followers_count > 100:
        score += 0.4
        reasons.append("High follower count with few posts")
    
    # Check if user follows many people but has few followers (follow-for-follow behavior)
    following_count = user.following.count()
    if following_count > followers_count * 3 and following_count > 50:
        score += 0.2
        reasons.append("Excessive following behavior")
    
    # Check post patterns
    recent_posts = user.posts.order_by('-created_at')[:10]
    if recent_posts:
        total_caption_score = 0
        for post in recent_posts:
            total_caption_score += simple_fraud_score(post.caption)
        
        avg_caption_score = total_caption_score / len(recent_posts)
        if avg_caption_score > 0.5:
            score += avg_caption_score * 0.3
            reasons.append("High fraud score in recent posts")
    
    return {
        'score': min(1.0, score),
        'label': label_from_score(score),
        'reasons': reasons
    }


def auto_analyze_post(post: Post):
    """Automatically analyze a post for fraud when created"""
    score = simple_fraud_score(post.caption)
    label = label_from_score(score)
    
    # Update post fields
    post.fraud_score = score
    post.fraud_label = label
    post.save(update_fields=['fraud_score', 'fraud_label'])
    
    # Create fraud report
    FraudReport.objects.update_or_create(
        post=post,
        defaults={
            'score': score,
            'label': label,
            'details': {
                'caption': post.caption,
                'heuristic': 'auto_keyword',
                'auto_analyzed': True
            },
        },
    )
    
    return score, label


def auto_analyze_reel(reel: Reel):
    """Automatically analyze a reel for fraud when created"""
    score = simple_fraud_score(reel.caption)
    label = label_from_score(score)
    
    # Update reel fields
    reel.fraud_score = score
    reel.fraud_label = label
    reel.save(update_fields=['fraud_score', 'fraud_label'])
    
    return score, label


@login_required
@require_POST
def analyze_post(request, post_id: int):
    post = Post.objects.get(pk=post_id)
    score = simple_fraud_score(post.caption)
    label = label_from_score(score)
    report, _ = FraudReport.objects.update_or_create(
        post=post,
        defaults={
            'score': score,
            'label': label,
            'details': {'caption': post.caption, 'heuristic': 'keyword'},
        },
    )
    post.fraud_score = score
    post.fraud_label = label
    post.save(update_fields=['fraud_score', 'fraud_label'])
    # If AJAX/HTMX, return JSON. Otherwise redirect back to the referring page with a flash message
    is_ajax = request.headers.get('x-requested-with') == 'XMLHttpRequest' or request.headers.get('HX-Request') == 'true'
    if is_ajax:
        return JsonResponse({'score': score, 'label': label, 'post_id': post.id})
    messages.success(request, f"Fraud analyzed: {label.title()} ({score:.2f})")
    return HttpResponseRedirect(request.META.get('HTTP_REFERER', reverse('home')))


@login_required
@require_POST
def analyze_user(request, username: str):
    """Analyze a user's account for fraud patterns"""
    user = User.objects.get(username=username)
    analysis = analyze_user_account(user)
    
    is_ajax = request.headers.get('x-requested-with') == 'XMLHttpRequest' or request.headers.get('HX-Request') == 'true'
    if is_ajax:
        return JsonResponse(analysis)
    
    messages.success(request, f"User analyzed: {analysis['label'].title()} ({analysis['score']:.2f})")
    return HttpResponseRedirect(request.META.get('HTTP_REFERER', reverse('home')))


@login_required
@require_POST
def analyze_all_posts(request):
    """Analyze all posts for fraud (admin function)"""
    from social.models import Post
    posts = Post.objects.filter(fraud_score=0.0)  # Only analyze posts not yet analyzed
    analyzed_count = 0
    
    for post in posts:
        auto_analyze_post(post)
        analyzed_count += 1
    
    messages.success(request, f"Analyzed {analyzed_count} posts for fraud")
    return HttpResponseRedirect(request.META.get('HTTP_REFERER', reverse('home')))

# Create your views here.
