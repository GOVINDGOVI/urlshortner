from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from .forms import URLForm, SignUpForm
from .models import URL
from django.core.paginator import Paginator
from django.http import HttpResponseRedirect, Http404
from django.urls import reverse
import uuid



def home(request):
  
    return redirect("list_urls")

def generate_short_code():
    # generate unique 6-char code (retry if collision)
    for _ in range(6):
        code = uuid.uuid4().hex[:6]
        if not URL.objects.filter(short_code=code).exists():
            return code
    # fallback longer
    return uuid.uuid4().hex[:10]

# SIGNUP
def signup_page(request):
    if request.method == 'POST':
        form = SignUpForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('login')
    else:
        form = SignUpForm()
    return render(request, 'signup.html', {'form': form})

# LOGIN
from django.contrib.auth.forms import AuthenticationForm
def login_page(request):
    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            username = form.cleaned_data.get('username')
            password = form.cleaned_data.get('password')
            user = authenticate(username=username, password=password)
            if user:
                login(request, user)
                return redirect('list_urls')
    else:
        form = AuthenticationForm()
    return render(request, 'login.html', {'form': form})

# LOGOUT
@login_required(login_url='/login/')
def logout_view(request):
    if request.method == 'POST':
        logout(request)
        return redirect('login')
    return render(request, 'logout.html', {'user': request.user})

# CREATE URL (limit to 5 per user)
@login_required(login_url='/login/')
def create_url(request):
    if request.method == 'POST':
        form = URLForm(request.POST)
        user_url_count = URL.objects.filter(user=request.user).count()
        if user_url_count >= 5:
            return render(request, 'url_create.html', {
                'form': form,
                'error': 'You can add only 5 URLs.'
            })
        if form.is_valid():
            url_obj = form.save(commit=False)
            url_obj.user = request.user
            url_obj.short_code = generate_short_code()
            url_obj.save()
            return redirect('list_urls')
    else:
        form = URLForm()
    return render(request, 'url_create.html', {'form': form})

# LIST with pagination & optional search query
@login_required(login_url='/login/')
def list_urls(request):
    q = request.GET.get('q', '')
    urls = URL.objects.filter(user=request.user).order_by('-created_at')
    if q:
        urls = urls.filter(models.Q(title__icontains=q) | models.Q(original_url__icontains=q))

    paginator = Paginator(urls, 2)  # 5 per page
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    return render(request, 'url_list.html', {'page_obj': page_obj, 'q': q})

# UPDATE
@login_required(login_url='/login/')
def update_url(request, pk):
    url = get_object_or_404(URL, pk=pk, user=request.user)
    if request.method == 'POST':
        form = URLForm(request.POST, instance=url)
        if form.is_valid():
            form.save()
            return redirect('list_urls')
    else:
        form = URLForm(instance=url)
    return render(request, 'url_update.html', {'form': form})

# DELETE
@login_required(login_url='/login/')
def delete_url(request, pk):
    url = get_object_or_404(URL, pk=pk, user=request.user)
    if request.method == 'POST':
        url.delete()
        return redirect('list_urls')
    return render(request, 'url_delete.html', {'url': url})

# REDIRECT short code -> original_url and count clicks
from django.shortcuts import HttpResponsePermanentRedirect
def redirect_short(request, code):
    try:
        url_obj = URL.objects.get(short_code=code)
    except URL.DoesNotExist:
        raise Http404("Short URL not found")
    url_obj.clicks += 1
    url_obj.save(update_fields=['clicks'])
    return HttpResponseRedirect(url_obj.original_url)
