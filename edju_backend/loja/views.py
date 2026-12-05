from decimal import Decimal
from django.db import transaction
from django.shortcuts import get_object_or_404
from django.db.models import Q
from rest_framework import generics
from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework.exceptions import ValidationError
from .models import Produto, Carrinho, ItemCarrinho, Pedido, ItemPedido
from .serializers import ProdutoSerializer, ItemSerializer, QuantidadeSerializer, FinalizacaoSerializer

FRETE = Decimal('15.00')

class Produtos(generics.ListAPIView):
    serializer_class = ProdutoSerializer
    def get_queryset(self):
        busca = self.request.query_params.get('q', '').strip()
        return Produto.objects.filter(ativo=True).filter(Q(nome__icontains=busca) | Q(descricao__icontains=busca) | Q(categoria__icontains=busca)).order_by('id')

class Detalhe(generics.RetrieveAPIView):
    queryset = Produto.objects.filter(ativo=True)
    serializer_class = ProdutoSerializer

def valores(carrinho):
    itens = list(carrinho.itens.select_related('produto').all())
    subtotal = sum((i.produto.preco * i.quantidade for i in itens), Decimal('0.00'))
    frete = FRETE if itens else Decimal('0.00')
    return itens, subtotal, frete

def resumo(carrinho, request):
    itens, subtotal, frete = valores(carrinho)
    return {'id': str(carrinho.id), 'finalizado': carrinho.finalizado, 'itens': [{'id': i.id, 'produto': ProdutoSerializer(i.produto, context={'request':request}).data, 'quantidade': i.quantidade, 'subtotal': str(i.produto.preco*i.quantidade)} for i in itens], 'subtotal': str(subtotal), 'frete': str(frete), 'total': str(subtotal+frete)}

def aberto(pk):
    carrinho = get_object_or_404(Carrinho.objects.select_for_update(), pk=pk)
    if carrinho.finalizado:
        raise ValidationError('Carrinho já finalizado.')
    return carrinho

@api_view(['POST'])
def criar_carrinho(request):
    return Response(resumo(Carrinho.objects.create(), request), status=201)

@api_view(['GET'])
def consultar_carrinho(request, pk):
    return Response(resumo(get_object_or_404(Carrinho, pk=pk), request))

@api_view(['POST'])
@transaction.atomic
def adicionar(request, pk):
    carrinho = aberto(pk)
    dados = ItemSerializer(data=request.data)
    dados.is_valid(raise_exception=True)
    produto = get_object_or_404(Produto, pk=dados.validated_data['produto_id'], ativo=True)
    item, criado = ItemCarrinho.objects.get_or_create(carrinho=carrinho, produto=produto, defaults={'quantidade': dados.validated_data['quantidade']})
    if not criado:
        item.quantidade += dados.validated_data['quantidade']
        if item.quantidade > 99:
            raise ValidationError('Máximo de 99 unidades por produto.')
        item.save()
    return Response({'mensagem':'Produto adicionado ao carrinho.', **resumo(carrinho, request)}, status=201)

@api_view(['PATCH','DELETE'])
@transaction.atomic
def alterar(request, pk, item_id):
    carrinho = aberto(pk)
    item = get_object_or_404(ItemCarrinho, pk=item_id, carrinho=carrinho)
    if request.method == 'DELETE':
        item.delete()
        mensagem = 'Produto removido.'
    else:
        dados = QuantidadeSerializer(data=request.data)
        dados.is_valid(raise_exception=True)
        if not item.produto.ativo:
            raise ValidationError('Produto indisponível. Remova-o do carrinho.')
        item.quantidade = dados.validated_data['quantidade']
        item.save()
        mensagem = 'Quantidade atualizada.'
    return Response({'mensagem':mensagem, **resumo(carrinho, request)})

@api_view(['POST'])
@transaction.atomic
def finalizar(request, pk):
    carrinho = aberto(pk)
    dados = FinalizacaoSerializer(data=request.data)
    dados.is_valid(raise_exception=True)
    itens, subtotal, frete = valores(carrinho)
    if not itens:
        raise ValidationError('Carrinho vazio.')
    if any(not i.produto.ativo for i in itens):
        raise ValidationError('Remova os produtos indisponíveis antes de finalizar.')
    pedido = dados.save(carrinho=carrinho, subtotal=subtotal, frete=frete, total=subtotal+frete)
    ItemPedido.objects.bulk_create([ItemPedido(pedido=pedido, produto=i.produto, nome=i.produto.nome, preco_unitario=i.produto.preco, quantidade=i.quantidade) for i in itens])
    carrinho.finalizado = True
    carrinho.save(update_fields=['finalizado'])
    return Response({'mensagem':'Pedido registrado com sucesso. Pagamento simulado.', 'pedido_id':pedido.pk, 'subtotal':str(subtotal), 'frete':str(frete), 'total':str(pedido.total)}, status=201)
