from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, authenticate, logout
from django.contrib.auth.decorators import login_required
from .forms import UserRegistrationForm, ArchiveFileForm
from .models import ArchiveFile
from .forms import ContactForm
from .models import ContactMessage
from django.contrib import messages
from django.db.models import Q
from django.core.mail import send_mail
from django.conf import settings
from django.http import FileResponse, Http404
import os
from django.views.decorators.http import require_POST


def register(request):
    if request.method == 'POST':
        form = UserRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            messages.success(request, 'Registration successful. Please sign in to continue.')
            return redirect('login')
    else:
        form = UserRegistrationForm()
    return render(request, 'archive/register.html', {'form': form})


def user_login(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)
        if user:
            login(request, user)
            return redirect('file_list')
        else:
            messages.error(request, 'Invalid credentials')
    return render(request, 'archive/login.html')


def user_logout(request):
    logout(request)
    return redirect('login')


@login_required
def file_list(request):
    q = request.GET.get('q', '').strip()
    ft = request.GET.get('ft', '').strip().lower()

    files = ArchiveFile.objects.filter(owner=request.user)
    if q:
        files = files.filter(Q(title__icontains=q) | Q(description__icontains=q))

    if ft and ft != 'all':
        if ft == 'image':
            files = files.filter(
                Q(uploaded_file__iendswith='.jpg') |
                Q(uploaded_file__iendswith='.jpeg') |
                Q(uploaded_file__iendswith='.png') |
                Q(uploaded_file__iendswith='.gif')
            )
        else:
            files = files.filter(uploaded_file__iendswith='.' + ft)

    files = files.order_by('-created_at')
    return render(request, 'archive/file_list.html', {'files': files, 'q': q, 'ft': ft})


@login_required
def file_create(request):
    if request.method == 'POST':
        form = ArchiveFileForm(request.POST, request.FILES)
        if form.is_valid():
            obj = form.save(commit=False)
            obj.owner = request.user
            obj.save()
            messages.success(request, 'File uploaded.')
            return redirect('file_list')
    else:
        form = ArchiveFileForm()
    return render(request, 'archive/file_form.html', {'form': form})


@login_required
def file_update(request, pk):
    obj = get_object_or_404(ArchiveFile, pk=pk, owner=request.user)
    if request.method == 'POST':
        form = ArchiveFileForm(request.POST, request.FILES, instance=obj)
        if form.is_valid():
            form.save()
            messages.success(request, 'File updated.')
            return redirect('file_list')
    else:
        form = ArchiveFileForm(instance=obj)
    return render(request, 'archive/file_form.html', {'form': form})


@login_required
def file_delete(request, pk):
    obj = get_object_or_404(ArchiveFile, pk=pk, owner=request.user)
    if request.method == 'POST':
        try:
            obj.uploaded_file.delete(save=False)
        except Exception:
            pass
        obj.delete()
        messages.success(request, 'File permanently deleted.')
        return redirect('file_list')
    return render(request, 'archive/file_confirm_delete.html', {'object': obj})


def home(request):
    return render(request, 'archive/home.html')


def privacy(request):
    return render(request, 'archive/privacy.html')


def terms(request):
    return render(request, 'archive/terms.html')


def contact(request):
    if request.method == 'POST':
        form = ContactForm(request.POST)
        if form.is_valid():
            msg = form.save()
            # Try to send an email if email settings are configured
            try:
                subject = msg.subject or f'Contact form message from {msg.name}'
                body = f"From: {msg.name} <{msg.email}>\n\n{msg.message}"
                from_email = getattr(settings, 'DEFAULT_FROM_EMAIL', None)
                recipient_list = [a[1] for a in getattr(settings, 'ADMINS', [])] or []
                if from_email and recipient_list:
                    send_mail(subject, body, from_email, recipient_list, fail_silently=True)
            except Exception:
                pass
            messages.success(request, 'Thank you — your message has been received.')
            return redirect('contact')
    else:
        form = ContactForm()
    return render(request, 'archive/contact.html', {'form': form})


@login_required
def file_download(request, pk):
    obj = get_object_or_404(ArchiveFile, pk=pk, owner=request.user)
    if not obj.uploaded_file:
        raise Http404('File not found')
    filename = os.path.basename(obj.uploaded_file.name)

    # If server is configured to offload protected files to Nginx (X-Accel-Redirect),
    # set the internal redirect header and let the webserver serve the file.
    # Configure in settings.py:
    # X_ACCEL_REDIRECT_PREFIX = '/protected_media/'
    x_accel_prefix = getattr(settings, 'X_ACCEL_REDIRECT_PREFIX', None)
    if x_accel_prefix:
        # internal path should map to the file's location relative to MEDIA_ROOT
        internal_path = os.path.join(x_accel_prefix.rstrip('/'), obj.uploaded_file.name)
        response = HttpResponse(content_type='application/octet-stream')
        response['Content-Disposition'] = f'attachment; filename="{filename}"'
        response['X-Accel-Redirect'] = internal_path
        return response

    # Fallback: serve directly from Django (suitable for development)
    try:
        filehandle = obj.uploaded_file.open('rb')
    except Exception:
        raise Http404('Unable to open file')
    response = FileResponse(filehandle, as_attachment=True, filename=filename)
    return response


@login_required
@require_POST
def dummy_require_post_holder(request):
    # placeholder to keep require_POST import working in other contexts
    return redirect('file_list')

