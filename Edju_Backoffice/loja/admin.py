from decimal import Decimal
from django.contrib import admin
from django.db import transaction
from django.db.models import Sum
from django.template.response import TemplateResponse
from django.urls import path, reverse
from django.utils.html import format_html
from django.utils import timezone
from django.shortcuts import get_object_or_404
from django.core.exceptions import PermissionDenied
from .models import Produto, Pedido, ItemPedido, HistoricoPedido

admin.site.site_header = 'Edju | Backoffice'
admin.site.site_title = 'Edju'
admin.site.index_title = 'Gerenciamento da loja'

@admin.register(Produto)
class ProdutoAdmin(admin.ModelAdmin):
    list_display = ('nome','categoria','tamanho','cor','preco','ativo')
    list_filter = ('categoria','cor','ativo')
    search_fields = ('nome','descricao')
    actions = ['ocultar','reabilitar']
    @admin.action(description='Ocultar produtos selecionados', permissions=['change'])
    def ocultar(self, request, queryset):
        self.message_user(request, f'{queryset.update(ativo=False)} produto(s) ocultado(s).')
    @admin.action(description='Reabilitar produtos selecionados', permissions=['change'])
    def reabilitar(self, request, queryset):
        self.message_user(request, f'{queryset.update(ativo=True)} produto(s) reabilitado(s).')
    def has_delete_permission(self, request, obj=None): return False

class ItemPedidoInline(admin.TabularInline):
    model = ItemPedido
    extra = 0
    can_delete = False
    readonly_fields = ('produto','nome','preco_unitario','quantidade')
    def has_add_permission(self, request, obj=None): return False

class HistoricoInline(admin.TabularInline):
    model = HistoricoPedido
    extra = 0
    can_delete = False
    readonly_fields = ('anterior','novo','administrador','criado_em')
    def has_add_permission(self, request, obj=None): return False
    def has_change_permission(self, request, obj=None): return False

@admin.register(Pedido)
class PedidoAdmin(admin.ModelAdmin):
    change_list_template = 'admin/loja/pedido_lista.html'
    list_display = ('id','nome','total','status','criado_em','etiqueta_link')
    list_filter = ('status','pagamento','criado_em')
    search_fields = ('=id','nome','cpf','email')
    date_hierarchy = 'criado_em'
    readonly_fields = ('carrinho','nome','cpf','email','telefone','cep','endereco','numero','bairro','cidade','uf','complemento','pagamento','subtotal','frete','total','criado_em')
    inlines = (ItemPedidoInline, HistoricoInline)
    def has_add_permission(self, request): return False
    def has_delete_permission(self, request, obj=None): return False
    @transaction.atomic
    def save_model(self, request, obj, form, change):
        anterior = Pedido.objects.select_for_update().get(pk=obj.pk).status
        super().save_model(request,obj,form,change)
        if anterior != obj.status:
            HistoricoPedido.objects.create(pedido=obj,anterior=anterior,novo=obj.status,administrador=request.user.get_username())
    def get_urls(self):
        return [path('metricas/', self.admin_site.admin_view(self.metricas), name='loja_pedido_metricas'),path('<int:pk>/etiqueta/', self.admin_site.admin_view(self.etiqueta), name='loja_pedido_etiqueta')] + super().get_urls()
    @admin.display(description='Etiqueta')
    def etiqueta_link(self,obj):
        return format_html('<a href="{}">Imprimir</a>',reverse('admin:loja_pedido_etiqueta',args=[obj.pk]))
    def etiqueta(self,request,pk):
        pedido=get_object_or_404(Pedido,pk=pk)
        if not self.has_view_or_change_permission(request,pedido): raise PermissionDenied
        return TemplateResponse(request,'admin/loja/etiqueta.html',{'pedido':pedido})
    def metricas(self,request):
        if not self.has_view_or_change_permission(request): raise PermissionDenied
        hoje=timezone.localdate()
        try:
            ano=int(request.GET.get('ano',hoje.year)); mes=int(request.GET.get('mes',hoje.month))
            if not 1<=ano<=9999 or not 1<=mes<=12: raise ValueError
        except ValueError: ano,mes=hoje.year,hoje.month
        def calcular(q):
            validos=q.exclude(status='cancelado'); n=validos.count(); total=validos.aggregate(v=Sum('total'))['v'] or Decimal('0')
            return dict(pedidos=q.count(), itens=ItemPedido.objects.filter(pedido__in=validos).aggregate(v=Sum('quantidade'))['v'] or 0, total=total, ticket=total/n if n else Decimal('0'))
        anual=Pedido.objects.filter(criado_em__year=ano)
        return TemplateResponse(request,'admin/loja/metricas.html',{**self.admin_site.each_context(request),'title':'Métricas Edju','ano':ano,'mes':mes,'mensal':calcular(anual.filter(criado_em__month=mes)),'anual':calcular(anual)})
