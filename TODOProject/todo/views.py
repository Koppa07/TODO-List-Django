from django.shortcuts import render
from django.shortcuts import HttpResponse

from forms import UserForm, TodoForm
from models import User, Todo

def registrationView(request):
    if request.method == 'POST':
        form = UserForm(request.POST)
        if form.is_valid():
            user = form.save()
            return HttpResponse('The user registered successfully!')

    else:
        form = UserForm()
        user = User.objects
        return render(request, 'registration.html', {'form':form, 'user': user})
