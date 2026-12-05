# Vezlora — Frontend
Frontend independente em HTML, CSS e JavaScript, sem npm. Usa o backend Django já entregue, com SQLite e imagens locais servidas pelo Django.

## Como executar no Windows
1. Extraia este ZIP ao lado da pasta edju_backend (não dentro dela).
2. No terminal do backend, mantenha o Django rodando na porta `8002`: `.\.venv\Scripts\python manage.py runserver 127.0.0.1:8002`.
3. Abra outro terminal na pasta edju_frontend e execute `python -m http.server 5501 --bind 127.0.0.1`.
4. Abra http://127.0.0.1:5501/ no navegador. Não abra o HTML diretamente via file://. A extensão Live Server do VS Code na porta 5501 também funciona.

Se o catálogo estiver vazio, no backend execute `python manage.py popular` usando o ambiente virtual. Se o banco ainda não tiver sido preparado, siga o README do backend (migrações e popular).

## Estrutura
- index.html: estrutura, cabeçalho e navegação.
- style.css: identidade roxa/branca, responsividade.
- app.js: rotas por hash, integração REST via fetch, mensagens, formulários e persistência do UUID da sacola em localStorage.

## Fotos da demonstração
As fotos de roupas são imagens ilustrativas do Unsplash, guardadas localmente em `edju_backend/media/produtos`. As imagens menores usadas na galeria são recortes das fotos originais, não ângulos adicionais. Elas não representam estoque real.

Fontes: [camiseta](https://images.unsplash.com/photo-1521572163474-6864f9cf17ab), [calça](https://images.unsplash.com/photo-1594633312681-425c7b97ccd1), [casaco](https://images.unsplash.com/photo-1539109136881-3be0616acf4b), [vestido](https://images.unsplash.com/photo-1496747611176-843222e1e57c), [conjunto](https://images.unsplash.com/photo-1515886657613-9f3515b0c78f) e [jaqueta](https://images.unsplash.com/photo-1591047139829-d91aecb6caea). Consulte a [licença do Unsplash](https://unsplash.com/license).

## API usada
GET /api/produtos/?q=... (pesquisa no servidor); GET /api/produtos/{id}/; POST /api/carrinhos/; GET /api/carrinhos/{uuid}/; POST /api/carrinhos/{uuid}/itens/; PATCH e DELETE /api/carrinhos/{uuid}/itens/{id}/; POST /api/carrinhos/{uuid}/finalizar/. O backend faz os cálculos, valida CPF e demais dados e grava o pedido. O frontend não armazena dados pessoais nem recebe dados de cartão. Pagamento simulado.

O cadastro, edição e exclusão de produtos são feitos no painel autenticado do Django em `http://127.0.0.1:8002/admin/`. O catálogo da API é somente para leitura. Nome, descrição, preço, categoria, tamanho, cor e imagens do produto são apresentados nos detalhes.

## Roteiro de teste acadêmico
Pesquise um produto, abra os detalhes e alterne as três imagens; adicione duas unidades; abra a sacola e altere/remova itens; recarregue a página e confira a persistência; adicione novamente e finalize com dados fictícios. CPF inválido deve ser rejeitado pelo servidor. Exemplo de CPF para teste: 529.982.247-25. Confira a confirmação e o número do pedido. Para testar o layout móvel use as ferramentas de desenvolvedor do navegador.

Projeto acadêmico local, não destinado à produção. O layout é responsivo; valide em diferentes navegadores e resoluções conforme o roteiro da atividade.
