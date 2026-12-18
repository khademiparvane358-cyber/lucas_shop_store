from django.urls import path
from django.views.generic import RedirectView
from . import views

urlpatterns = [
    path('support/', views.support, name='support'),
    path('support/login/', RedirectView.as_view(pattern_name='accounts:login'), name='support_login'),
    path('support/register/', RedirectView.as_view(pattern_name='accounts:register'), name='support_register'),
    path('support/logout/', RedirectView.as_view(pattern_name='accounts:logout'), name='support_logout'),
    path('support/api/messages/', views.support_messages, name='support_messages'),
    path('support/api/inbox/', views.support_inbox, name='support_inbox'),
    path('support/api/conversation/<int:conversation_id>/', views.staff_conversation, name='staff_conversation'),
]
