import json
import random
from datetime import date, timedelta
from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.views.decorators.http import require_POST
from django.utils import timezone
from django.db import IntegrityError
from .models import WellnestUser, CheckIn, CarePulse, LoveNote, GentleGoal, ChatMessage, PrivacySettings
from .forms import SignupForm, LoginForm


def index(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    return redirect('login')


# ─── NESTI AI ─────────────────────────────────────────────────────────────────
NESTI_RESPONSES = {
    'stress': [
        "I hear you — stress can feel so heavy sometimes. Take a slow breath with me: in for 4, hold for 4, out for 4. You're doing so much already, and that matters. 💚",
        "It's okay to feel overwhelmed. Remember, you don't have to carry everything at once. What's one small thing you can set aside for today? I'm here for you. 🌿",
        "Stress is a signal that you care. Let's be gentle with yourself today — a short walk, some water, or even five quiet minutes can reset everything. You've got this. 🌸",
    ],
    'sleep': [
        "Rest is medicine, and your body knows it. Try keeping your phone away 30 minutes before bed and let your mind settle. You deserve deep, healing sleep tonight. 🌙",
        "Sleep troubles are so common during this season of life. A warm drink, soft music, or a quick body scan meditation can ease you into rest. I'm proud of you for noticing. 💤",
        "Your body is working hard — let sleep be your recharge. Even a short nap counts! Tomorrow will feel lighter with some rest. 🌟",
    ],
    'family': [
        "Family love truly is one of the most powerful medicines. Lean into those connections today — a hug, a message, or a shared meal can lift your spirit beautifully. 💛",
        "It's wonderful that you have people who care. And they're lucky to have you too. Don't hesitate to reach out when you need support — that's what family is for. 🌺",
        "Your circle of love is a strength. Nurture those connections gently, and remember that accepting help is just as brave as giving it. 💚",
    ],
    'food': [
        "Nourishing your body is an act of self-love. Even small upgrades — an extra glass of water, a piece of fruit — count as care. You're doing beautifully. 🍎",
        "Food affects how we feel in such deep ways. Try to include something colorful and fresh today, even if everything else feels messy. Your body will thank you. 🥗",
        "Be kind to yourself around food. Some days are harder than others, and that's perfectly okay. What's one nourishing thing you could have today? 🌻",
    ],
    'sad': [
        "I'm so glad you shared that with me. Sadness is a valid and important feeling — it tells us something matters. You don't have to push it away. Just breathe, and know I'm here. 💙",
        "Even on your grey days, you are worthy of love and care. Be as gentle with yourself as you would be with your dearest friend. This feeling will pass. 🌧️💚",
        "Thank you for trusting me with how you feel. Sadness doesn't mean weakness — it means you're human and you feel deeply. What's one small comfort you could give yourself right now? 🫂",
    ],
    'happy': [
        "That joy is so beautiful to hear! Hold onto it, share it, let it ripple outward. Happy days are worth celebrating, big or small. 🌟✨",
        "Your happiness is a gift — to yourself and everyone around you. What made today feel good? Let's treasure it! 💛",
        "This is wonderful! Keep noticing what brings you this lightness — those things are your personal wellness map. 🌸",
    ],
    'tired': [
        "Tiredness is your body asking for kindness. Even 10 minutes of rest — lying down, closing your eyes — can restore something in you. You give so much; please give to yourself too. 💤",
        "Being tired is so understandable. Try not to push through everything today. Rest is productive. You matter more than your to-do list. 🌿",
        "Your exhaustion is valid. Is there one thing on your list today that could wait? Protecting your energy is wisdom, not laziness. 💚",
    ],
    'default': [
        "Thank you for sharing with me. Remember, each small step you take toward your wellbeing matters deeply. You are doing better than you think. 🌸",
        "I'm always here for you. How you feel today is valid, and tomorrow is a fresh start. Keep going — you are stronger than you know. 💚",
        "You reached out, and that already took courage. I see you, I'm with you, and I believe in your journey. What would feel supportive right now? 🌟",
        "Every day you show up for yourself is a win. Be proud of the little things — they add up to something beautiful. 💛",
        "Wellness is a journey, not a destination. You're on the right path just by being here and paying attention to how you feel. That's everything. 🌺",
    ]
}

NESTI_TIPS = [
    "Drink a full glass of water first thing in the morning — it wakes up your body gently. 💧",
    "Take 5 minutes today to sit quietly and notice three things you're grateful for. 🌿",
    "A short walk outside, even 10 minutes, can completely shift your mood and energy. 🚶‍♀️",
    "Rest is not laziness. Giving yourself permission to pause is an act of profound self-love. 💚",
    "Reach out to someone you love today — a message, a call, even a smile. Connection heals. 💛",
    "Eat something colorful today. Your body thrives on variety and nourishment. 🥗",
    "Before bed tonight, write one thing that went well today, however small. ✨",
    "Deep breathing for 2 minutes activates your calm nervous system. Try it right now! 🌸",
    "You don't need to be productive every moment. Some days, simply existing is enough. 🌙",
    "Celebrate yourself today — not for what you do, but for who you are. You are enough. 🌺",
    "Hydration, sunlight, and movement are your three daily superpowers. Even a little counts. ☀️",
    "It's okay to say no. Protecting your peace is a form of self-care, not selfishness. 🛡️",
    "Your feelings are valid — all of them. Allow yourself to feel without judgment. 💙",
    "A moment of stillness is never wasted. Pause, breathe, and notice you're still here. 🌟",
]


def get_nesti_response(message, user):
    msg_lower = message.lower()
    for keyword, responses in NESTI_RESPONSES.items():
        if keyword in msg_lower:
            return random.choice(responses)
    return random.choice(NESTI_RESPONSES['default'])


def get_health_score(user):
    """Calculate 7-day health score (0-100)"""
    today = date.today()
    week_ago = today - timedelta(days=7)
    checkins = CheckIn.objects.filter(user=user, date__gte=week_ago)
    if not checkins.exists():
        return 0

    score = 0
    for c in checkins:
        if c.sleep == 'Good': score += 15
        elif c.sleep == 'Okay': score += 7
        if c.activity in ['Walked', 'Yoga/Exercise']: score += 15
        elif c.activity == 'Rested': score += 5
        if c.diet == 'Healthy': score += 15
        elif c.diet == 'Normal': score += 8
        if c.mood in ['Happy', 'Calm']: score += 5

    max_score = checkins.count() * 50
    return min(100, int((score / max_score) * 100)) if max_score > 0 else 0


def get_streak(user):
    today = date.today()
    streak = 0
    check_date = today
    while True:
        if CheckIn.objects.filter(user=user, date=check_date).exists():
            streak += 1
            check_date -= timedelta(days=1)
        else:
            break
    return streak


# ─── AUTH VIEWS ───────────────────────────────────────────────────────────────
def signup_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    form = SignupForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        data = form.cleaned_data
        try:
            user = WellnestUser.objects.create_user(
                email=data['email'],
                name=data['name'],
                password=data['password'],
                role=data['role']
            )
            if data['role'] == 'family' and data.get('mother_email'):
                mother = WellnestUser.objects.filter(
                    email=data['mother_email'].lower(), role='mother'
                ).first()
                if mother:
                    user.linked_mother = mother
                    user.save()
            PrivacySettings.objects.create(user=user)
            login(request, user)
            return redirect('dashboard')
        except IntegrityError:
            form.add_error('email', 'This email is already registered. Please sign in instead.')
    return render(request, 'wellnest/auth/signup.html', {'form': form})


def login_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    form = LoginForm(request.POST or None)
    error = None
    if request.method == 'POST' and form.is_valid():
        user = authenticate(
            request,
            username=form.cleaned_data['email'],
            password=form.cleaned_data['password']
        )
        if user:
            login(request, user)
            return redirect('dashboard')
        else:
            error = "Invalid email or password."
    return render(request, 'wellnest/auth/login.html', {'form': form, 'error': error})


def logout_view(request):
    logout(request)
    return redirect('login')


# ─── DASHBOARD ────────────────────────────────────────────────────────────────
@login_required
def dashboard_view(request):
    user = request.user
    today = date.today()
    today_checkin = CheckIn.objects.filter(user=user, date=today).first()
    streak = get_streak(user)
    tip_index = today.timetuple().tm_yday % len(NESTI_TIPS)
    tip = NESTI_TIPS[tip_index]

    unread_pulses = 0
    if user.role == 'mother':
        unread_pulses = CarePulse.objects.filter(recipient=user, is_read=False).count()

    return render(request, 'wellnest/dashboard.html', {
        'user': user,
        'today': today,
        'today_checkin': today_checkin,
        'streak': streak,
        'tip': tip,
        'unread_pulses': unread_pulses,
    })


# ─── CHECK-IN ─────────────────────────────────────────────────────────────────
@login_required
def checkin_view(request):
    user = request.user
    today = date.today()
    existing = CheckIn.objects.filter(user=user, date=today).first()
    return render(request, 'wellnest/checkin.html', {
        'existing': existing,
        'today': today,
    })


@login_required
@require_POST
def checkin_submit(request):
    user = request.user
    today = date.today()

    entry, created = CheckIn.objects.update_or_create(
        user=user, date=today,
        defaults={
            'mood': request.POST.get('mood', ''),
            'sleep': request.POST.get('sleep', ''),
            'activity': request.POST.get('activity', ''),
            'diet': request.POST.get('diet', ''),
            'notes': request.POST.get('notes', ''),
        }
    )
    return JsonResponse({'success': True, 'mood': entry.mood, 'created': created})


# ─── WELLNESS JOURNEY ─────────────────────────────────────────────────────────
@login_required
def journey_view(request):
    user = request.user
    today = date.today()
    health_score = get_health_score(user)
    streak = get_streak(user)

    # Tree state
    if health_score >= 75:
        tree_state = 'flourishing'
        tree_emoji = '🌳'
    elif health_score >= 50:
        tree_state = 'growing'
        tree_emoji = '🌿'
    elif health_score >= 25:
        tree_state = 'struggling'
        tree_emoji = '🌱'
    else:
        tree_state = 'bare'
        tree_emoji = '🪨'

    # Last 30 days for calendar
    calendar_data = []
    for i in range(29, -1, -1):
        d = today - timedelta(days=i)
        c = CheckIn.objects.filter(user=user, date=d).first()
        if c:
            if c.mood in ['Happy', 'Calm']:
                color = 'green'
            elif c.mood in ['Stressed', 'Sad']:
                color = 'red'
            else:
                color = 'yellow'
        else:
            color = 'none'
        calendar_data.append({'date': d.strftime('%d'), 'color': color})

    # Last 14 days for charts
    sleep_data = []
    mood_data = []
    chart_labels = []
    for i in range(13, -1, -1):
        d = today - timedelta(days=i)
        c = CheckIn.objects.filter(user=user, date=d).first()
        chart_labels.append(d.strftime('%b %d'))
        sleep_val = {'Good': 3, 'Okay': 2, 'Poor': 1}.get(c.sleep if c else '', 0)
        mood_val = {'Happy': 5, 'Calm': 4, 'Neutral': 3, 'Tired': 2, 'Sad': 1, 'Stressed': 1}.get(c.mood if c else '', 0)
        sleep_data.append(sleep_val)
        mood_data.append(mood_val)

    # Badges
    total_checkins = CheckIn.objects.filter(user=user).count()
    healthy_diet = CheckIn.objects.filter(user=user, diet='Healthy').count()
    active_days = CheckIn.objects.filter(user=user, activity__in=['Walked', 'Yoga/Exercise']).count()
    good_sleep = CheckIn.objects.filter(user=user, sleep='Good').count()
    happy_days = CheckIn.objects.filter(user=user, mood__in=['Happy', 'Calm']).count()
    pulses_received = CarePulse.objects.filter(recipient=user).count()

    badges = [
        {'name': 'Early Riser', 'emoji': '🌅', 'earned': good_sleep >= 3, 'desc': '3+ good sleep days'},
        {'name': 'Nourished', 'emoji': '🥗', 'earned': healthy_diet >= 3, 'desc': '3+ healthy diet days'},
        {'name': 'Step Queen', 'emoji': '👟', 'earned': active_days >= 3, 'desc': '3+ active days'},
        {'name': 'Inner Peace', 'emoji': '🧘', 'earned': total_checkins >= 7, 'desc': '7 check-ins completed'},
        {'name': 'Loved', 'emoji': '💌', 'earned': pulses_received >= 1, 'desc': 'Received a care pulse'},
        {'name': 'On Fire', 'emoji': '🔥', 'earned': streak >= 7, 'desc': '7-day streak'},
    ]

    return render(request, 'wellnest/journey.html', {
        'health_score': health_score,
        'streak': streak,
        'tree_state': tree_state,
        'tree_emoji': tree_emoji,
        'calendar_data': json.dumps(calendar_data),
        'sleep_data': json.dumps(sleep_data),
        'mood_data': json.dumps(mood_data),
        'chart_labels': json.dumps(chart_labels),
        'badges': badges,
        'streak_rings': streak // 7,
        'streak_ring_list': list(range(1, (streak // 7) + 1)),
    })


# ─── FAMILY — MOTHER SIDE ─────────────────────────────────────────────────────
@login_required
def family_mother_view(request):
    user = request.user
    pulses = CarePulse.objects.filter(recipient=user).select_related('sender')[:20]
    notes = LoveNote.objects.filter(recipient=user).select_related('sender')[:20]
    goals = GentleGoal.objects.filter(recipient=user).select_related('sender')
    # Mark pulses as read
    CarePulse.objects.filter(recipient=user, is_read=False).update(is_read=True)
    return render(request, 'wellnest/family_mother.html', {
        'pulses': pulses,
        'notes': notes,
        'goals': goals,
    })


@login_required
@require_POST
def complete_goal(request, goal_id):
    goal = GentleGoal.objects.get(pk=goal_id, recipient=request.user)
    goal.is_completed = True
    goal.completed_at = timezone.now()
    goal.save()
    return JsonResponse({'success': True})


# ─── FAMILY — FAMILY MEMBER SIDE ──────────────────────────────────────────────
@login_required
def family_member_view(request):
    return render(request, 'wellnest/family_member.html')


@login_required
@require_POST
def send_care_pulse(request):
    user = request.user
    mother = user.linked_mother
    if not mother:
        return JsonResponse({'success': False, 'error': 'No linked mother account'})
    message = request.POST.get('message', 'Thinking of you 💛')
    CarePulse.objects.create(sender=user, recipient=mother, message=message)
    return JsonResponse({'success': True})


@login_required
@require_POST
def send_love_note(request):
    user = request.user
    mother = user.linked_mother
    if not mother:
        return JsonResponse({'success': False, 'error': 'No linked mother account'})
    content = request.POST.get('content', '')
    if content.strip():
        LoveNote.objects.create(sender=user, recipient=mother, content=content)
    return JsonResponse({'success': True})


@login_required
@require_POST
def send_gentle_goal(request):
    user = request.user
    mother = user.linked_mother
    if not mother:
        return JsonResponse({'success': False, 'error': 'No linked mother account'})
    text = request.POST.get('text', '')
    if text.strip():
        GentleGoal.objects.create(sender=user, recipient=mother, text=text)
    return JsonResponse({'success': True})


# ─── NESTI AI CHAT ────────────────────────────────────────────────────────────
@login_required
def nesti_view(request):
    user = request.user
    history = ChatMessage.objects.filter(user=user).order_by('sent_at')[:50]
    return render(request, 'wellnest/nesti.html', {'history': history})


@login_required
@require_POST
def nesti_chat_api(request):
    user = request.user
    message = request.POST.get('message', '').strip()
    if not message:
        return JsonResponse({'success': False})

    ChatMessage.objects.create(user=user, sender='user', text=message)
    reply = get_nesti_response(message, user)
    ChatMessage.objects.create(user=user, sender='nesti', text=reply)
    return JsonResponse({'success': True, 'reply': reply})


# ─── SANCTUARY ────────────────────────────────────────────────────────────────
@login_required
def sanctuary_view(request):
    return render(request, 'wellnest/sanctuary.html')


# ─── REPORTS ──────────────────────────────────────────────────────────────────
@login_required
def reports_view(request):
    user = request.user
    today = date.today()
    week_ago = today - timedelta(days=7)
    month_ago = today - timedelta(days=30)

    weekly = CheckIn.objects.filter(user=user, date__gte=week_ago)
    monthly = CheckIn.objects.filter(user=user, date__gte=month_ago)

    stats = {
        'checkins': weekly.count(),
        'good_sleep': weekly.filter(sleep='Good').count(),
        'active_days': weekly.filter(activity__in=['Walked', 'Yoga/Exercise']).count(),
    }

    mood_dist = {
        'Happy': monthly.filter(mood='Happy').count(),
        'Calm': monthly.filter(mood='Calm').count(),
        'Neutral': monthly.filter(mood='Neutral').count(),
        'Tired': monthly.filter(mood='Tired').count(),
        'Sad': monthly.filter(mood='Sad').count(),
        'Stressed': monthly.filter(mood='Stressed').count(),
    }

    sleep_trend, mood_trend, labels = [], [], []
    for i in range(29, -1, -1):
        d = today - timedelta(days=i)
        c = CheckIn.objects.filter(user=user, date=d).first()
        labels.append(d.strftime('%b %d'))
        sleep_trend.append({'Good': 3, 'Okay': 2, 'Poor': 1}.get(c.sleep if c else '', 0))
        mood_trend.append({'Happy': 5, 'Calm': 4, 'Neutral': 3, 'Tired': 2, 'Sad': 1, 'Stressed': 1}.get(c.mood if c else '', 0))

    health_score = get_health_score(user)
    if health_score >= 75:
        insight = "You are absolutely flourishing this month! Your consistent check-ins, active days, and mindful choices are building something truly beautiful. Keep nurturing yourself — you deserve every bit of this wellness. 🌳✨"
    elif health_score >= 50:
        insight = "You're making wonderful progress on your wellness journey! Some days are harder than others, and that's perfectly okay. Your commitment to showing up for yourself is inspiring. Keep going, one gentle step at a time. 🌿💚"
    elif health_score >= 25:
        insight = "Life has been a bit challenging lately, and you're still here, still trying — that matters so much. Even small moments of self-care count. Be gentle with yourself this coming month. 🌱💙"
    else:
        insight = "Starting is the hardest part, and you've already taken that step by being here. Every check-in, every moment of reflection is a seed planted. Your wellness journey is just beginning — and I'll be with you every step. 🌸💛"

    return render(request, 'wellnest/reports.html', {
        'stats': stats,
        'mood_dist': json.dumps(mood_dist),
        'sleep_trend': json.dumps(sleep_trend),
        'mood_trend': json.dumps(mood_trend),
        'labels': json.dumps(labels),
        'insight': insight,
        'health_score': health_score,
    })


# ─── PRIVACY SETTINGS ─────────────────────────────────────────────────────────
@login_required
def privacy_view(request):
    user = request.user
    privacy, _ = PrivacySettings.objects.get_or_create(user=user)
    return render(request, 'wellnest/privacy.html', {'privacy': privacy})


@login_required
@require_POST
def privacy_save(request):
    user = request.user
    privacy, _ = PrivacySettings.objects.get_or_create(user=user)
    privacy.share_mood = request.POST.get('share_mood') == 'true'
    privacy.share_sleep = request.POST.get('share_sleep') == 'true'
    privacy.share_activity = request.POST.get('share_activity') == 'true'
    privacy.privacy_level = request.POST.get('privacy_level', 'full')
    privacy.save()
    return JsonResponse({'success': True})
