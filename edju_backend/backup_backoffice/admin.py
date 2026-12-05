from django.contrib import admin

from .models import ItemPedido, Pedido, Produto

admin.site.site_header = 'Vezlora | Administração'
admin.site.site_title = 'Vezlora'
admin.site.index_title = 'Gerenciamento da loja'


@admin.register(Produto)
class ProdutoAdmin(admin.ModelAdmin):
    list_display = ('nome', 'categoria', 'tamanho', 'cor', 'preco')
    list_filter = ('categoria', 'cor')
    search_fields = ('nome', 'descricao')


class ItemPedidoInline(admin.TabularInline):
    model = ItemPedido
    extra = 0
    can_delete = False
    readonly_fields = ('produto', 'nome', 'preco_unitario', 'quantidade')


@admin.register(Pedido)
class PedidoAdmin(admin.ModelAdmin):
    list_display = ('id', 'nome', 'email', 'total', 'criado_em')
    list_filter = ('pagamento', 'criado_em')
    search_fields = ('nome', 'cpf', 'email')
    readonly_fields = (
        'carrinho', 'nome', 'cpf', 'email', 'telefone', 'cep', 'endereco',
        'numero', 'bairro', 'cidade', 'uf', 'complemento', 'pagamento',
        'subtotal', 'frete', 'total', 'criado_em',
    )
    inlines = (ItemPedidoInline,)

    def has_add_permission(self, request):
        return False

    def has_delete_permission(self, request, obj=None):
        return False
