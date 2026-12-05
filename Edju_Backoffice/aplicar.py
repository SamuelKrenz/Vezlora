from pathlib import Path
import shutil, sys
root=Path(sys.argv[1]).resolve() if len(sys.argv)>1 else Path.cwd()
if not (root/'manage.py').exists(): raise SystemExit('Informe a pasta edju_backend que contém manage.py.')
source=Path(__file__).resolve().parent
models=root/'loja/models.py'; views=root/'loja/views.py'
m=models.read_text(encoding='utf-8'); v=views.read_text(encoding='utf-8')
if 'class HistoricoPedido' in m: raise SystemExit('Alteração já aplicada.')
changes=[("class Produto(models.Model):", "class Produto(models.Model):\n    ativo = models.BooleanField(default=True)"), ("class Pedido(models.Model):", "class Pedido(models.Model):\n    STATUS = [('pendente','Pendente'),('confirmado','Confirmado'),('cancelado','Cancelado')]\n    status = models.CharField(max_length=15, choices=STATUS, default='pendente')")]
for old,new in changes:
    if old not in m: raise SystemExit('Modelo incompatível: '+old)
    m=m.replace(old,new,1)
m+='''\n\nclass HistoricoPedido(models.Model):
    pedido = models.ForeignKey(Pedido, related_name='historico', on_delete=models.PROTECT)
    anterior = models.CharField(max_length=15)
    novo = models.CharField(max_length=15)
    administrador = models.CharField(max_length=150)
    criado_em = models.DateTimeField(auto_now_add=True)
    class Meta:
        ordering = ['-criado_em', '-id']
'''
for old,new in [('Produto.objects.filter(Q(nome','Produto.objects.filter(ativo=True).filter(Q(nome'),('queryset = Produto.objects.all()','queryset = Produto.objects.filter(ativo=True)'),("pk=dados.validated_data['produto_id'])","pk=dados.validated_data['produto_id'], ativo=True)"),('item.quantidade = dados.validated_data','if not item.produto.ativo:\n            raise ValidationError(\'Produto indisponível. Remova-o do carrinho.\')\n        item.quantidade = dados.validated_data'),("if not itens:\n        raise ValidationError('Carrinho vazio.')","if not itens:\n        raise ValidationError('Carrinho vazio.')\n    if any(not i.produto.ativo for i in itens):\n        raise ValidationError('Remova os produtos indisponíveis antes de finalizar.')")]:
    if old not in v: raise SystemExit('View incompatível: '+old)
    v=v.replace(old,new,1)
backup=root/'backup_backoffice'; backup.mkdir(exist_ok=False)
for p in [models,views,root/'loja/admin.py']:
    shutil.copy2(p,backup/p.name)
if (root/'db.sqlite3').exists(): shutil.copy2(root/'db.sqlite3',backup/'db.sqlite3')
models.write_text(m,encoding='utf-8');views.write_text(v,encoding='utf-8')
for p in (source/'loja').rglob('*'):
    if p.is_file():
        target=root/'loja'/p.relative_to(source/'loja');target.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(p,target)
print('Arquivos aplicados. Execute makemigrations, migrate e createsuperuser.')
