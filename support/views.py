import json

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.views import LoginView
from django.http import JsonResponse
from django.views.decorators.http import require_http_methods
from django.views.decorators.csrf import ensure_csrf_cookie
from django.utils import timezone
from django.db.models import Max, Count, Q, F

from .models import SupportConversation, SupportMessage


class SupportLoginView(LoginView):
    template_name = 'registration/login.html'
    redirect_authenticated_user = True


def support_register(request):
    if request.user.is_authenticated:
        return redirect('support')

    form = UserCreationForm(request.POST or None)

    if request.method == 'POST' and form.is_valid():
        user = form.save()
        login(request, user)
        return redirect('support')

    return render(request, 'registration/register.html', {'form': form})


def message_data(message):
    return {
        'id': message.id,
        'body': message.body,
        'sender': message.sender.username,
        'is_staff': message.sender.is_staff,
        'time': timezone.localtime(message.created_at).strftime('%H:%M'),
        'date': timezone.localtime(message.created_at).strftime('%Y/%m/%d'),
    }


@login_required(login_url='/login/')
@ensure_csrf_cookie
def support(request):
    if request.user.is_staff:
        return render(request, 'support.html', {'admin_inbox': True})
    return render(request, 'support.html', {'admin_inbox': False})


@login_required(login_url='/login/')
@require_http_methods(['GET', 'POST'])
def support_messages(request):
    if request.user.is_staff:
        return JsonResponse({'error': 'از صندوق پیام‌های مدیر استفاده کنید.'}, status=403)

    conversation, _ = SupportConversation.objects.get_or_create(user=request.user)

    if request.method == 'GET':
        try:
            after = max(0, int(request.GET.get('after', 0)))
        except (ValueError, TypeError):
            after = 0

        messages = conversation.messages.filter(id__gt=after).select_related('sender')
        return JsonResponse({'messages': [message_data(m) for m in messages]})

    try:
        data = json.loads(request.body)
        body = data.get('body', '').strip()
    except (ValueError, AttributeError, TypeError):
        return JsonResponse({'error': 'درخواست نامعتبر است.'}, status=400)

    if not body:
        return JsonResponse({'error': 'پیام خالی است.'}, status=400)

    if len(body) > 4000:
        return JsonResponse({'error': 'حداکثر طول پیام ۴۰۰۰ کاراکتر است.'}, status=400)

    message = SupportMessage.objects.create(
        conversation=conversation,
        sender=request.user,
        body=body
    )

    conversation.updated_at = timezone.now()
    conversation.save(update_fields=['updated_at'])

    return JsonResponse({'success': True, 'message': message_data(message)})


def staff_required(user):
    return user.is_authenticated and user.is_staff


@login_required(login_url='/login/')
@user_passes_test(staff_required, login_url='/login/')
@require_http_methods(['GET'])
def support_inbox(request):
    search = request.GET.get('q', '').strip()

    conversations = SupportConversation.objects.select_related('user').filter(
        messages__isnull=False
    ).annotate(
        unread_count=Count(
            'messages',
            filter=(
                Q(messages__sender__is_staff=False) &
                (
                    Q(admin_last_read_at__isnull=True) |
                    Q(messages__created_at__gt=F('admin_last_read_at'))
                )
            ),
            distinct=True
        )
    ).distinct().order_by('-updated_at')

    if search:
        conversations = conversations.filter(
            user__username__icontains=search
        )

    result = []

    for conversation in conversations:
        last = conversation.messages.select_related('sender').order_by(
            '-created_at'
        ).first()

        result.append({
            'id': conversation.id,
            'username': conversation.user.username,
            'last_message': last.body[:120] if last else '',
            'last_time': timezone.localtime(last.created_at).strftime('%H:%M') if last else '',
            'last_id': last.id if last else 0,
            'unread_count': conversation.unread_count,
        })

    return JsonResponse({'conversations': result})


@login_required(login_url='/login/')
@user_passes_test(staff_required, login_url='/login/')
@require_http_methods(['GET', 'POST'])
def staff_conversation(request, conversation_id):
    conversation = get_object_or_404(
        SupportConversation.objects.select_related('user'),
        id=conversation_id
    )

    if request.method == 'GET':
        try:
            after = max(0, int(request.GET.get('after', 0)))
        except (ValueError, TypeError):
            after = 0

        conversation.admin_last_read_at = timezone.now()
        conversation.save(update_fields=['admin_last_read_at'])

        messages = conversation.messages.filter(
            id__gt=after
        ).select_related('sender')

        return JsonResponse({
            'username': conversation.user.username,
            'messages': [message_data(m) for m in messages]
        })

    try:
        data = json.loads(request.body)
        body = data.get('body', '').strip()
    except (ValueError, AttributeError, TypeError):
        return JsonResponse({'error': 'درخواست نامعتبر است.'}, status=400)

    if not body:
        return JsonResponse({'error': 'پیام خالی است.'}, status=400)

    if len(body) > 4000:
        return JsonResponse({'error': 'حداکثر طول پیام ۴۰۰۰ کاراکتر است.'}, status=400)

    message = SupportMessage.objects.create(
        conversation=conversation,
        sender=request.user,
        body=body
    )

    conversation.updated_at = timezone.now()
    conversation.save(update_fields=['updated_at'])

    return JsonResponse({'success': True, 'message': message_data(message)})
