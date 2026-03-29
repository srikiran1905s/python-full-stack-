from django.contrib import admin
from .models import WellnestUser, CheckIn, CarePulse, LoveNote, GentleGoal, ChatMessage, PrivacySettings


@admin.register(WellnestUser)
class WellnestUserAdmin(admin.ModelAdmin):
    list_display = ['name', 'email', 'role', 'linked_mother', 'date_joined']
    list_filter = ['role']
    search_fields = ['name', 'email']


@admin.register(CheckIn)
class CheckInAdmin(admin.ModelAdmin):
    list_display = ['user', 'date', 'mood', 'sleep', 'activity', 'diet']
    list_filter = ['mood', 'sleep', 'date']
    search_fields = ['user__name']


@admin.register(CarePulse)
class CarePulseAdmin(admin.ModelAdmin):
    list_display = ['sender', 'recipient', 'message', 'is_read', 'sent_at']


@admin.register(LoveNote)
class LoveNoteAdmin(admin.ModelAdmin):
    list_display = ['sender', 'recipient', 'is_read', 'sent_at']


@admin.register(GentleGoal)
class GentleGoalAdmin(admin.ModelAdmin):
    list_display = ['sender', 'recipient', 'text', 'is_completed', 'sent_at']


@admin.register(ChatMessage)
class ChatMessageAdmin(admin.ModelAdmin):
    list_display = ['user', 'sender', 'text', 'sent_at']


@admin.register(PrivacySettings)
class PrivacySettingsAdmin(admin.ModelAdmin):
    list_display = ['user', 'share_mood', 'share_sleep', 'share_activity', 'privacy_level']
