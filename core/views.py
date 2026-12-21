from django.shortcuts import render, redirect


def home(request):
    return render(request, 'home.html')


def explore(request):
    return redirect('marketplace:home')


def about(request):
    return render(request, 'about.html')
