import uuid
from django.db import models
from django.core.validators import MinValueValidator
from decimal import Decimal

class Produto(models.Model):
    ativo = models.BooleanField(default=True)
    nome = models.CharField(max_length=150)
    descricao = models.TextField()
    preco = models.DecimalField(max_digits=10, decimal_places=2, validators=[MinValueValidator(Decimal('0.01'))])
    categoria = models.CharField(max_length=10, choices=[('masculina','Masculina'),('feminina','Feminina')])
    tamanho = models.CharField(max_length=50)
    cor = models.CharField(max_length=50)
    imagem1 = models.ImageField(upload_to='produtos/')
    imagem2 = models.ImageField(upload_to='produtos/')
    imagem3 = models.ImageField(upload_to='produtos/')

class Carrinho(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    finalizado = models.BooleanField(default=False)

class ItemCarrinho(models.Model):
    carrinho = models.ForeignKey(Carrinho, related_name='itens', on_delete=models.CASCADE)
    produto = models.ForeignKey(Produto, on_delete=models.PROTECT)
    quantidade = models.PositiveIntegerField(validators=[MinValueValidator(1)])
    class Meta:
        constraints = [models.UniqueConstraint(fields=['carrinho','produto'], name='produto_unico_carrinho')]

class Pedido(models.Model):
    STATUS = [('pendente','Pendente'),('confirmado','Confirmado'),('cancelado','Cancelado')]
    status = models.CharField(max_length=15, choices=STATUS, default='pendente')
    carrinho = models.OneToOneField(Carrinho, on_delete=models.PROTECT)
    nome = models.CharField(max_length=150)
    cpf = models.CharField(max_length=11)
    email = models.EmailField()
    telefone = models.CharField(max_length=15)
    cep = models.CharField(max_length=8)
    endereco = models.CharField(max_length=200)
    numero = models.CharField(max_length=20)
    bairro = models.CharField(max_length=100)
    cidade = models.CharField(max_length=100)
    uf = models.CharField(max_length=2)
    complemento = models.CharField(max_length=150, blank=True)
    pagamento = models.CharField(max_length=10, choices=[('pix','Pix'),('cartao','Cartão'),('boleto','Boleto')])
    subtotal = models.DecimalField(max_digits=14, decimal_places=2)
    frete = models.DecimalField(max_digits=10, decimal_places=2)
    total = models.DecimalField(max_digits=14, decimal_places=2)
    criado_em = models.DateTimeField(auto_now_add=True)

class ItemPedido(models.Model):
    pedido = models.ForeignKey(Pedido, related_name='itens', on_delete=models.CASCADE)
    produto = models.ForeignKey(Produto, on_delete=models.PROTECT)
    nome = models.CharField(max_length=150)
    preco_unitario = models.DecimalField(max_digits=10, decimal_places=2)
    quantidade = models.PositiveIntegerField()


class HistoricoPedido(models.Model):
    pedido = models.ForeignKey(Pedido, related_name='historico', on_delete=models.PROTECT)
    anterior = models.CharField(max_length=15)
    novo = models.CharField(max_length=15)
    administrador = models.CharField(max_length=150)
    criado_em = models.DateTimeField(auto_now_add=True)
    class Meta:
        ordering = ['-criado_em', '-id']
