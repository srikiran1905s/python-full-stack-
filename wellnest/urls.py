from django.urls import path
from . import views

urlpatterns = [
    path('', views.index, name='index'),
    path('family-member/', views.family_member_view, name='family_member'),
    # Auth
    path('login/', views.login_view, name='login'),
    path('signup/', views.signup_view, name='signup'),
    path('logout/', views.logout_view, name='logout'),

    # Dashboard
    path('dashboard/', views.dashboard_view, name='dashboard'),

    # Check-in
    path('checkin/', views.checkin_view, name='checkin'),
    path('checkin/submit/', views.checkin_submit, name='checkin_submit'),

    # Wellness Journey
    path('journey/', views.journey_view, name='journey'),

    # Family — Mother
    path('family/', views.family_mother_view, name='family_mother'),
    path('family/goal/<int:goal_id>/complete/', views.complete_goal, name='complete_goal'),

    # Family — Family Member
    path('family/member/', views.family_member_view, name='family_member'),
    path('family/pulse/send/', views.send_care_pulse, name='send_care_pulse'),
    path('family/note/send/', views.send_love_note, name='send_love_note'),
    path('family/goal/send/', views.send_gentle_goal, name='send_gentle_goal'),

    # Nesti AI
    path('nesti/', views.nesti_view, name='nesti'),
    path('nesti/chat/', views.nesti_chat_api, name='nesti_chat'),

    # Sanctuary
    path('sanctuary/', views.sanctuary_view, name='sanctuary'),

    # Reports
    path('reports/', views.reports_view, name='reports'),

    # Privacy
    path('privacy/', views.privacy_view, name='privacy'),
    path('privacy/save/', views.privacy_save, name='privacy_save'),
]
