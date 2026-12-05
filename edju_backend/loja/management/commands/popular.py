from django.core.management.base import BaseCommand
from loja.models import Produto
from django.conf import settings
from PIL import Image, ImageOps

class Command(BaseCommand):
    help = 'Cria produtos demonstrativos com fotografias locais.'
    def handle(self, *args, **kwargs):
        produtos = [
            ('Camiseta básica roxa', 'Camiseta básica branca', 'Modelo básico de manga curta e gola redonda.', '59.90', 'masculina', 'P, M, G, GG', 'Branco', 'vezlora_camiseta.jpg'),
            ('Calça masculina preta', 'Calça jogger rosa', 'Calça jogger de cintura alta com bolsos laterais.', '129.90', 'feminina', 'P, M, G, GG', 'Rosa', 'vezlora_calca.jpg'),
            ('Blusa feminina branca', 'Casaco azul claro', 'Casaco azul com faixa para amarração na cintura.', '199.90', 'feminina', 'P, M, G, GG', 'Azul claro', 'vezlora_casaco.jpg'),
            ('Vestido lilás', 'Vestido floral', 'Vestido claro com estampa floral e cintura marcada.', '149.90', 'feminina', 'P, M, G, GG', 'Floral', 'vezlora_vestido.jpg'),
            ('Moletom masculino branco', 'Conjunto de moletom amarelo', 'Conjunto amarelo com blusa cropped e calça jogger.', '179.90', 'feminina', 'P, M, G, GG', 'Amarelo', 'vezlora_moletom.jpg'),
            ('Saia feminina roxa', 'Jaqueta bomber caramelo', 'Jaqueta bomber com fechamento frontal e bolsos.', '189.90', 'masculina', 'P, M, G, GG', 'Caramelo', 'vezlora_jaqueta.jpg'),
        ]
        pasta = settings.MEDIA_ROOT / 'produtos'
        pasta.mkdir(parents=True, exist_ok=True)
        for n, (nome_antigo, nome, descricao, preco, categoria, tamanho, cor, foto) in enumerate(produtos, 1):
            imagens = {}
            with Image.open(pasta / foto) as imagem:
                original = imagem.convert('RGB')
            largura, altura = original.size
            recortes = (
                original,
                original.crop((int(largura * .1), int(altura * .12), int(largura * .9), int(altura * .88))),
                original.crop((int(largura * .2), int(altura * .2), int(largura * .8), int(altura * .8))),
            )
            for vista, recorte in enumerate(recortes, 1):
                arquivo = f'vezlora_{n}_{vista}.jpg'
                ImageOps.fit(recorte, (600, 700)).save(pasta / arquivo, quality=88)
                imagens[f'imagem{vista}'] = 'produtos/' + arquivo
            produto = Produto.objects.filter(nome__in=(nome_antigo, nome)).first()
            if produto is None:
                produto = Produto(nome=nome)
            produto.nome = nome
            produto.descricao = descricao
            produto.preco = preco
            produto.categoria = categoria
            produto.tamanho = tamanho
            produto.cor = cor
            for campo, caminho in imagens.items():
                setattr(produto, campo, caminho)
            produto.save()
        self.stdout.write(self.style.SUCCESS('6 produtos demonstrativos da Vezlora cadastrados.'))
