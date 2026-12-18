from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from .forms import AdForm
from .models import Ad

@login_required
def create_ad(request):
    if request.method == 'POST':
        form = AdForm(request.POST, request.FILES)
        if form.is_valid():
            ad = form.save(commit=False)
            ad.seller = request.user
            ad.save()
            return redirect('my_ads')
    else:
        form = AdForm()

    return render(request, 'create_ad.html', {'form': form})

@login_required
def my_ads(request):
    ads = Ad.objects.filter(seller=request.user).order_by('-created_at')
    return render(request, 'my_ads.html', {'ads': ads})
