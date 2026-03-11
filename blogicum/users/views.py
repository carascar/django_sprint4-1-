from django.shortcuts import render, redirect
#from django.contrib.auth import get_user_model
from django.contrib.auth.forms import UserCreationForm
#from django.urls import reverse_lazy
#from django.views.generic import CreateView
from django.contrib.auth import login



def registration(request):
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect('blog:index')
    else:
        form = UserCreationForm()

    context = {'form': form}
    return render(request, 'registration/registration_form.html', context)