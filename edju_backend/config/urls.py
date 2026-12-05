from django.urls import path
from django.contrib import admin
from django.conf import settings
from django.conf.urls.static import static
from loja import views
urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/produtos/', views.Produtos.as_view()),
    path('api/produtos/<int:pk>/', views.Detalhe.as_view()),
    path('api/carrinhos/', views.criar_carrinho),
    path('api/carrinhos/<uuid:pk>/', views.consultar_carrinho),
    path('api/carrinhos/<uuid:pk>/itens/', views.adicionar),
    path('api/carrinhos/<uuid:pk>/itens/<int:item_id>/', views.alterar),
    path('api/carrinhos/<uuid:pk>/finalizar/', views.finalizar),
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
