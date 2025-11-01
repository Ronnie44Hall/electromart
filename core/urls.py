from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from products import views

urlpatterns = [
    path('admin/', admin.site.urls),

    # Homepage & product views
    path('', include('products.urls', namespace='products')),
    path('', views.homepage, name='home'),

    # Static pages (About, Contact)
    path('pages/', include('pages.urls', namespace='pages')),

    # Cart, Accounts, Payments
    path('cart/', include('cart.urls', namespace='cart')),
    path('payments/', include('payments.urls', namespace='payments')),
    path('accounts/', include('accounts.urls', namespace='accounts')),
]

if settings.DEBUG:
    urlpatterns += [
        path("__reload__/", include("django_browser_reload.urls")),
    ]
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
