from django.db import models
from django.contrib.auth.models import AbstractBaseUser, BaseUserManager
from django.utils import timezone


class WellnestUserManager(BaseUserManager):
    def create_user(self, email, name, password=None, role='mother'):
        if not email:
            raise ValueError("Email is required")
        email = self.normalize_email(email)
        user = self.model(email=email, name=name, role=role)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, email, name, password=None):
        user = self.create_user(email, name, password, role='mother')
        user.is_admin = True
        user.save(using=self._db)
        return user


class WellnestUser(AbstractBaseUser):
    ROLE_CHOICES = [('mother', 'Mother'), ('family', 'Family Member')]
    email = models.EmailField(unique=True)
    name = models.CharField(max_length=100)
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default='mother')
    linked_mother = models.ForeignKey(
        'self', null=True, blank=True, on_delete=models.SET_NULL,
        related_name='family_members'
    )
    date_joined = models.DateTimeField(default=timezone.now)
    is_active = models.BooleanField(default=True)
    is_admin = models.BooleanField(default=False)

    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['name']
    objects = WellnestUserManager()

    def __str__(self):
        return f"{self.name} ({self.role})"

    def has_perm(self, perm, obj=None):
        return True

    def has_module_perms(self, app_label):
        return True

    @property
    def is_staff(self):
        return self.is_admin


class CheckIn(models.Model):
    MOOD_CHOICES = [('Happy', 'Happy'), ('Calm', 'Calm'), ('Neutral', 'Neutral'),
                    ('Sad', 'Sad'), ('Stressed', 'Stressed'), ('Tired', 'Tired')]
    SLEEP_CHOICES = [('Poor', 'Poor'), ('Okay', 'Okay'), ('Good', 'Good')]
    ACTIVITY_CHOICES = [('Walked', 'Walked'), ('Yoga/Exercise', 'Yoga/Exercise'),
                        ('Rested', 'Rested'), ('Not Active', 'Not Active')]
    DIET_CHOICES = [('Healthy', 'Healthy'), ('Normal', 'Normal'),
                    ('Junk Food', 'Junk Food'), ('Skipped Meals', 'Skipped Meals')]

    user = models.ForeignKey(WellnestUser, on_delete=models.CASCADE, related_name='checkins')
    date = models.DateField(default=timezone.localdate)
    mood = models.CharField(max_length=20, choices=MOOD_CHOICES)
    sleep = models.CharField(max_length=20, choices=SLEEP_CHOICES)
    activity = models.CharField(max_length=30, choices=ACTIVITY_CHOICES)
    diet = models.CharField(max_length=20, choices=DIET_CHOICES)
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ['user', 'date']
        ordering = ['-date']

    def __str__(self):
        return f"{self.user.name} — {self.date} — {self.mood}"


class CarePulse(models.Model):
    sender = models.ForeignKey(WellnestUser, on_delete=models.CASCADE, related_name='sent_pulses')
    recipient = models.ForeignKey(WellnestUser, on_delete=models.CASCADE, related_name='received_pulses')
    message = models.CharField(max_length=300)
    is_read = models.BooleanField(default=False)
    sent_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-sent_at']

    def __str__(self):
        return f"Pulse from {self.sender.name} to {self.recipient.name}"


class LoveNote(models.Model):
    sender = models.ForeignKey(WellnestUser, on_delete=models.CASCADE, related_name='sent_notes')
    recipient = models.ForeignKey(WellnestUser, on_delete=models.CASCADE, related_name='received_notes')
    content = models.TextField()
    is_read = models.BooleanField(default=False)
    sent_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-sent_at']

    def __str__(self):
        return f"Note from {self.sender.name} to {self.recipient.name}"


class GentleGoal(models.Model):
    sender = models.ForeignKey(WellnestUser, on_delete=models.CASCADE, related_name='sent_goals')
    recipient = models.ForeignKey(WellnestUser, on_delete=models.CASCADE, related_name='received_goals')
    text = models.CharField(max_length=300)
    is_completed = models.BooleanField(default=False)
    sent_at = models.DateTimeField(auto_now_add=True)
    completed_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ['-sent_at']

    def __str__(self):
        return f"Goal from {self.sender.name}: {self.text[:40]}"


class ChatMessage(models.Model):
    SENDER_CHOICES = [('user', 'User'), ('nesti', 'Nesti')]
    user = models.ForeignKey(WellnestUser, on_delete=models.CASCADE, related_name='chat_messages')
    sender = models.CharField(max_length=10, choices=SENDER_CHOICES)
    text = models.TextField()
    sent_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['sent_at']

    def __str__(self):
        return f"[{self.sender}] {self.text[:40]}"


class PrivacySettings(models.Model):
    LEVEL_CHOICES = [('full', 'Full'), ('summary', 'Summary Only'), ('private', 'Private')]
    user = models.OneToOneField(WellnestUser, on_delete=models.CASCADE, related_name='privacy')
    share_mood = models.BooleanField(default=True)
    share_sleep = models.BooleanField(default=True)
    share_activity = models.BooleanField(default=True)
    privacy_level = models.CharField(max_length=10, choices=LEVEL_CHOICES, default='full')

    def __str__(self):
        return f"Privacy for {self.user.name}"
