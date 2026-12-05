from decimal import Decimal
from io import BytesIO

from django.contrib.auth import get_user_model
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import Client, TestCase
from django.urls import reverse
from PIL import Image
from rest_framework.test import APITestCase

from .models import Pedido, Produto


def imagem_teste(nome):
    buffer = BytesIO()
    Image.new('RGB', (1, 1), color='purple').save(buffer, format='PNG')
    return SimpleUploadedFile(nome, buffer.getvalue(), content_type='image/png')


def criar_produto(**alteracoes):
    dados = {
        'nome': 'Camiseta roxa',
        'descricao': 'Camiseta de algodão',
        'preco': Decimal('59.90'),
        'categoria': 'masculina',
        'tamanho': 'P, M, G',
        'cor': 'Roxo',
        'imagem1': 'produtos/a.png',
        'imagem2': 'produtos/b.png',
        'imagem3': 'produtos/c.png',
    }
    dados.update(alteracoes)
    return Produto.objects.create(**dados)

def dados_finalizacao(**alteracoes):
    dados = {
        'nome': 'Cliente Teste',
        'cpf': '529.982.247-25',
        'email': 'teste@example.com',
        'telefone': '47999999999',
        'cep': '89580-000',
        'endereco': 'Rua Exemplo',
        'numero': '10',
        'bairro': 'Centro',
        'cidade': 'Fraiburgo',
        'uf': 'SC',
        'pagamento': 'pix',
    }
    dados.update(alteracoes)
    return dados


class LojaApiTestes(APITestCase):
    def setUp(self):
        self.produto = criar_produto()

    def test_busca_por_nome_categoria_e_detalhes_do_produto(self):
        criar_produto(
            nome='Blusa branca',
            categoria='feminina',
            cor='Branco',
        )

        por_nome = self.client.get('/api/produtos/?q=roxa')
        por_categoria = self.client.get('/api/produtos/?q=feminina')
        detalhe = self.client.get(f'/api/produtos/{self.produto.pk}/')

        self.assertEqual(len(por_nome.data), 1)
        self.assertEqual(len(por_categoria.data), 1)
        self.assertEqual(detalhe.data['tamanho'], 'P, M, G')
        self.assertEqual(detalhe.data['cor'], 'Roxo')

    def test_recursos_inexistentes_retornam_404(self):
        carrinho = self.client.post('/api/carrinhos/', {}, format='json').data['id']

        self.assertEqual(self.client.get('/api/produtos/99999/').status_code, 404)
        self.assertEqual(
            self.client.get('/api/carrinhos/00000000-0000-0000-0000-000000000001/').status_code,
            404,
        )
        resposta = self.client.post(
            f'/api/carrinhos/{carrinho}/itens/',
            {'produto_id': 99999, 'quantidade': 1},
            format='json',
        )
        self.assertEqual(resposta.status_code, 404)

    def test_catalogo_publico_nao_permite_cadastro_sem_administrador(self):
        resposta = self.client.post('/api/produtos/', {}, format='json')
        self.assertEqual(resposta.status_code, 405)

    def test_quantidade_acima_do_limite_e_rejeitada(self):
        carrinho = self.client.post('/api/carrinhos/', {}, format='json').data['id']
        resposta = self.client.post(
            f'/api/carrinhos/{carrinho}/itens/',
            {'produto_id': self.produto.pk, 'quantidade': 100},
            format='json',
        )
        self.assertEqual(resposta.status_code, 400)

    def test_adicionar_alterar_e_remover_itens_recalcula_carrinho(self):
        carrinho = self.client.post('/api/carrinhos/', {}, format='json').data['id']
        url = f'/api/carrinhos/{carrinho}/'
        item = self.client.post(
            url + 'itens/',
            {'produto_id': self.produto.pk, 'quantidade': 2},
            format='json',
        )
        item_id = item.data['itens'][0]['id']
        self.assertEqual(item.data['total'], '134.80')

        alterado = self.client.patch(
            f'{url}itens/{item_id}/',
            {'quantidade': 3},
            format='json',
        )
        self.assertEqual(alterado.data['itens'][0]['quantidade'], 3)
        self.assertEqual(alterado.data['total'], '194.70')

        invalido = self.client.patch(
            f'{url}itens/{item_id}/',
            {'quantidade': 0},
            format='json',
        )
        self.assertEqual(invalido.status_code, 400)

        removido = self.client.delete(f'{url}itens/{item_id}/')
        self.assertEqual(removido.status_code, 200)
        self.assertEqual(removido.data['itens'], [])
        self.assertEqual(removido.data['total'], '0.00')

    def test_checkout_valida_campos_grava_pedido_e_fecha_carrinho(self):
        carrinho = self.client.post('/api/carrinhos/', {}, format='json').data['id']
        url = f'/api/carrinhos/{carrinho}/'
        self.client.post(
            url + 'itens/',
            {'produto_id': self.produto.pk, 'quantidade': 2},
            format='json',
        )
        dados = dados_finalizacao()

        dados_invalidos = {**dados, 'cpf': '111.111.111-11'}
        self.assertEqual(
            self.client.post(url + 'finalizar/', dados_invalidos, format='json').status_code,
            400,
        )
        self.assertEqual(
            self.client.post(url + 'finalizar/', {**dados, 'email': 'email-invalido'}, format='json').status_code,
            400,
        )
        dados_incompletos = {key: value for key, value in dados.items() if key != 'endereco'}
        self.assertEqual(
            self.client.post(url + 'finalizar/', dados_incompletos, format='json').status_code,
            400,
        )
        self.assertEqual(Pedido.objects.count(), 0)

        resposta = self.client.post(url + 'finalizar/', dados, format='json')
        self.assertEqual(resposta.status_code, 201)
        self.assertEqual(resposta.data['subtotal'], '119.80')
        self.assertEqual(resposta.data['total'], '134.80')
        self.assertEqual(Pedido.objects.count(), 1)
        self.assertEqual(self.client.post(url + 'finalizar/', dados, format='json').status_code, 400)

    def test_checkout_rejeita_carrinho_vazio_e_dados_de_entrega_invalidos(self):
        url_criar_carrinho = '/api/carrinhos/'
        carrinho_vazio = self.client.post(url_criar_carrinho, {}, format='json').data['id']
        resposta = self.client.post(
            f'/api/carrinhos/{carrinho_vazio}/finalizar/',
            dados_finalizacao(),
            format='json',
        )
        self.assertEqual(resposta.status_code, 400)

        carrinho = self.client.post(url_criar_carrinho, {}, format='json').data['id']
        self.client.post(
            f'/api/carrinhos/{carrinho}/itens/',
            {'produto_id': self.produto.pk, 'quantidade': 1},
            format='json',
        )
        for dados_invalidos in (
            dados_finalizacao(cep='123'),
            dados_finalizacao(telefone='abc'),
            dados_finalizacao(uf='XX'),
        ):
            resposta = self.client.post(
                f'/api/carrinhos/{carrinho}/finalizar/',
                dados_invalidos,
                format='json',
            )
            self.assertEqual(resposta.status_code, 400)
        self.assertEqual(Pedido.objects.count(), 0)


class GerenciamentoAdminTestes(TestCase):
    def setUp(self):
        usuario = get_user_model().objects.create_superuser(
            username='admin',
            email='admin@example.com',
            password='senha-de-teste',
        )
        self.client.force_login(usuario)

    def test_admin_cadastra_edita_e_exclui_produto(self):
        url_adicionar = reverse('admin:loja_produto_add')
        dados = {
            'nome': 'Vestido lilás',
            'descricao': 'Vestido de teste',
            'preco': '149.90',
            'categoria': 'feminina',
            'tamanho': 'P, M, G',
            'cor': 'Lilás',
            'imagem1': imagem_teste('frente.png'),
            'imagem2': imagem_teste('costas.png'),
            'imagem3': imagem_teste('detalhe.png'),
        }
        resposta = self.client.post(url_adicionar, dados)
        self.assertEqual(resposta.status_code, 302)
        produto = Produto.objects.get(nome='Vestido lilás')

        alteracoes = {
            'nome': 'Vestido roxo',
            'descricao': 'Vestido atualizado',
            'preco': '159.90',
            'categoria': 'feminina',
            'tamanho': 'M, G',
            'cor': 'Roxo',
        }
        resposta = self.client.post(
            reverse('admin:loja_produto_change', args=[produto.pk]),
            alteracoes,
        )
        self.assertEqual(resposta.status_code, 302)
        produto.refresh_from_db()
        self.assertEqual(produto.nome, 'Vestido roxo')
        self.assertEqual(produto.preco, Decimal('159.90'))
        self.assertEqual(produto.cor, 'Roxo')

        resposta = self.client.post(
            reverse('admin:loja_produto_delete', args=[produto.pk]),
            {'post': 'yes'},
        )
        self.assertEqual(resposta.status_code, 302)
        self.assertFalse(Produto.objects.filter(pk=produto.pk).exists())

    def test_admin_exige_autenticacao_e_permissao_para_consultar_pedidos(self):
        cliente_anonimo = Client()
        resposta = cliente_anonimo.get(reverse('admin:loja_produto_changelist'))
        self.assertEqual(resposta.status_code, 302)

        usuario_sem_permissao = get_user_model().objects.create_user(
            username='operador',
            password='senha-de-teste',
            is_staff=True,
        )
        self.client.logout()
        self.client.force_login(usuario_sem_permissao)
        resposta = self.client.get(reverse('admin:loja_pedido_changelist'))
        self.assertEqual(resposta.status_code, 403)

    def test_preco_negativo_e_rejeitado_no_formulario_admin(self):
        resposta = self.client.post(reverse('admin:loja_produto_add'), {
            'nome': 'Produto inválido',
            'descricao': 'Preço negativo',
            'preco': '-1.00',
            'categoria': 'masculina',
            'tamanho': 'M',
            'cor': 'Preto',
            'imagem1': imagem_teste('a.png'),
            'imagem2': imagem_teste('b.png'),
            'imagem3': imagem_teste('c.png'),
        })
        self.assertEqual(resposta.status_code, 200)
        self.assertFalse(Produto.objects.filter(nome='Produto inválido').exists())

    def test_campos_obrigatorios_vazios_nao_cadastram_produto(self):
        resposta = self.client.post(reverse('admin:loja_produto_add'), {
            'nome': '',
            'descricao': '',
            'preco': '',
            'categoria': '',
            'tamanho': '',
            'cor': '',
        })
        self.assertEqual(resposta.status_code, 200)
        self.assertEqual(Produto.objects.count(), 0)
