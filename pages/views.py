from django.shortcuts import render, redirect
from django.contrib import messages
from pages.forms import ContactForm

def homepage(request):
    return render(request, 'products/homepage.html')

def about_view(request):
    return render(request, 'pages/about.html')

def contact_view(request):
    if request.method == "POST":
        form = ContactForm(request.POST)
        if form.is_valid():
            form.save()  # save to DB
            messages.success(request, " Thank you! Your message has been sent successfully.")
            return redirect('pages:contact')  # reload page after submission
        else:
            messages.error(request, "Please correct the errors below.")
    else:
        form = ContactForm()

    return render(request, 'pages/contact.html', {'form': form})