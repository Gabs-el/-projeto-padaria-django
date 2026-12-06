# Padaria Artesanal — Documentação Técnica

Aplicação web desenvolvida em **Django 6.1.3** para exibição de catálogo de produtos de padaria e registro de pedidos online com confirmação e gerenciamento administrativo.

---

## 1. Visão Geral

O projeto implementa uma loja simples de padaria composta por um único aplicativo Django (`produtos`) configurado pelo pacote `config`, utilizando **SQLite** (`db.sqlite3`) para persistência de dados e templates HTML com CSS próprio para a interface do usuário.

### Funcionalidades atuais
- **Catálogo público (`/`)**: exibe os produtos cadastrados com `disponivel=True`, mostrando nome, descrição e preço em reais (`R$`).
- **Realização de pedidos (`/pedido/`)**: formulário com seleção de produto disponível, nome do cliente, telefone e quantidade, com cálculo automático do valor total (`produto.preco * quantidade`).
- **Confirmação de pedido (`/confirmacao/<pedido_id>/`)**: exibe o resumo do pedido recém-criado (número do pedido, produto, quantidade, preço unitário e total).
- **Administração (`/admin/`)**: gerenciamento de `Produto` e `Pedido` via Django Admin.

---

## 2. Stack e Ambiente

Verificado no ambiente virtual `.venv` do projeto:

| Componente | Versão / Valor |
|---|---|
| Python | `3.13.5` |
| Django | `6.1.3` |
| Banco de Dados | SQLite (`django.db.backends.sqlite3` -> `db.sqlite3`) |
| ASGI / WSGI | `asgiref==3.13.0` / `config.wsgi.application` |
| Parser SQL | `sqlparse==0.6.1` |
| Timezone Data | `tzdata==2026.6` |

> **Nota sobre pacotes no `.venv`:** o ambiente virtual também possui pacotes adicionais instalados (`Flask==3.1.3`, `Jinja2==3.1.6`, `Werkzeug==3.1.9`, `click==8.5.1`, `blinker==1.9.0`, `itsdangerous==2.2.0`, `MarkupSafe==3.0.4`, `automium==0.2.6`, `automium_web==0.1.1`, `legacy==0.1.7`), porém o código-fonte do projeto utiliza exclusivamente **Django**. Não há arquivo `requirements.txt` na raiz no momento.

---

## 3. Estrutura de Diretórios e Arquivos

```text
C:\Users\Adm\padaria\
├── db.sqlite3                                 # Banco de dados SQLite
├── manage.py                                  # Utilitário CLI administrativo do Django
├── config/                                    # Pacote de configuração do projeto
│   ├── __init__.py
│   ├── asgi.py                                # Ponto de entrada ASGI
│   ├── settings.py                            # Configurações globais do Django
│   ├── urls.py                                # Roteamento principal (admin + produtos)
│   └── wsgi.py                                # Ponto de entrada WSGI
└── produtos/                                  # Aplicativo principal (catálogo e pedidos)
    ├── __init__.py
    ├── admin.py                               # Registro dos models no Django Admin
    ├── apps.py                                # Configuração da app (ProdutosConfig)
    ├── models.py                              # Modelos Produto e Pedido
    ├── tests.py                               # Arquivo de testes (atualmente vazio)
    ├── urls.py                                # Rotas do aplicativo produtos
    ├── views.py                               # Views catalogo, fazer_pedido e confirmacao_pedido
    ├── migrations/
    │   ├── __init__.py
    │   ├── 0001_initial.py                    # Criação das tabelas Produto e Pedido
    │   └── 0002_pedido_total.py               # Adição do campo total em Pedido
    ├── static/
    │   └── produtos/
    │       └── style.css                      # Folha de estilos das páginas
    └── templates/
        └── produtos/
            ├── catalogo.html                  # Página inicial do catálogo
            ├── catalogo_backup.html           # Versão antiga/backup do catálogo
            ├── pedido.html                    # Página de formulário de pedido
            └── confirmacao.html               # Página de confirmação do pedido
```

---

## 4. Configurações do Projeto (`config/`)

### `config/settings.py`
Principais definições configuradas:
- **`BASE_DIR`**: `Path(__file__).resolve().parent.parent` (raiz `C:\Users\Adm\padaria`).
- **`DEBUG`**: `True` (modo de desenvolvimento).
- **`ALLOWED_HOSTS`**: `[]`.
- **`INSTALLED_APPS`**:
  - Apps padrão do Django: `django.contrib.admin`, `django.contrib.auth`, `django.contrib.contenttypes`, `django.contrib.sessions`, `django.contrib.messages`, `django.contrib.staticfiles`.
  - App local: `'produtos'`.
- **`MIDDLEWARE`**: `SecurityMiddleware`, `SessionMiddleware`, `CommonMiddleware`, `CsrfViewMiddleware`, `AuthenticationMiddleware`, `MessageMiddleware`, `XFrameOptionsMiddleware`.
- **`ROOT_URLCONF`**: `'config.urls'`.
- **`TEMPLATES`**: `DjangoTemplates` com `APP_DIRS = True` e context processors `request`, `auth` e `messages`.
- **`DATABASES`**: SQLite apontando para `BASE_DIR / 'db.sqlite3'`.
- **Internacionalização**: `LANGUAGE_CODE = 'en-us'`, `TIME_ZONE = 'UTC'`, `USE_I18N = True`, `USE_TZ = True`.
- **Arquivos estáticos**: `STATIC_URL = 'static/'`.
- **E-mail (`MAILERS`)**: configurado com `django.core.mail.backends.console.EmailBackend`.

### `config/urls.py`
Mapeia:
- `admin/` -> `admin.site.urls`
- `''` -> `include('produtos.urls')`

### `manage.py`, `config/asgi.py` e `config/wsgi.py`
Todos definem `DJANGO_SETTINGS_MODULE` como `'config.settings'` para execução via CLI, ASGI e WSGI, respectivamente.

---

## 5. Modelos de Dados (`produtos/models.py`)

```mermaid
erDiagram
    PRODUTO ||--o{ PEDIDO : "produto (PROTECT)"
    PRODUTO {
        BigAutoField id PK
        CharField nome "max_length=100"
        TextField descricao "blank=True"
        DecimalField preco "max_digits=5, decimal_places=2"
        BooleanField disponivel "default=False"
    }
    PEDIDO {
        BigAutoField id PK
        CharField cliente "max_length=100"
        CharField telefone "max_length=15"
        ForeignKey produto FK
        PositiveSmallIntegerField quantidade "MinValueValidator(1)"
        DateTimeField data "auto_now_add=True"
        CharField status "max_length=10"
        DecimalField total "max_digits=8, decimal_places=2, null=True, blank=True"
    }
```

### `Produto`
Representa um item vendido pela padaria.

| Campo | Tipo | Restrições / Opções | Descrição |
|---|---|---|---|
| `id` | `BigAutoField` | Chave primária automática | Identificador único do produto |
| `nome` | `CharField` | `max_length=100` | Nome do produto |
| `descricao` | `TextField` | `blank=True` | Descrição opcional |
| `preco` | `DecimalField` | `max_digits=5, decimal_places=2` | Preço unitário (até `999.99`) |
| `disponivel` | `BooleanField` | `default=False` | Define se aparece no catálogo e no formulário de pedidos |

- **`__str__(self)`**: retorna `self.nome`.

### `Pedido`
Representa um pedido feito por um cliente para um produto específico.

| Campo | Tipo | Restrições / Opções | Descrição |
|---|---|---|---|
| `id` | `BigAutoField` | Chave primária automática | Número identificador do pedido |
| `cliente` | `CharField` | `max_length=100` | Nome do cliente |
| `telefone` | `CharField` | `max_length=15` | Telefone de contato |
| `produto` | `ForeignKey` | `Produto`, `on_delete=models.PROTECT` | Produto selecionado (impede exclusão de produto vinculado a pedidos) |
| `quantidade` | `PositiveSmallIntegerField` | `validators=[MinValueValidator(1)]` | Quantidade solicitada (mínimo 1) |
| `data` | `DateTimeField` | `auto_now_add=True` | Data e hora de criação |
| `status` | `CharField` | `max_length=10` | Status do pedido |
| `total` | `DecimalField` | `max_digits=8, decimal_places=2, null=True, blank=True` | Valor total calculado do pedido |

### Histórico de Migrações (`produtos/migrations/`)
1. `0001_initial.py`: cria os modelos `Produto` e `Pedido`.
2. `0002_pedido_total.py`: adiciona o campo `total` ao modelo `Pedido`.

---

## 6. Rotas e Views (`produtos/urls.py` e `produtos/views.py`)

### Mapeamento de URLs

| Caminho | Nome da Rota | View | Métodos | Descrição |
|---|---|---|---|---|
| `/` | `catalogo` | `views.catalogo` | `GET` | Lista produtos com `disponivel=True` |
| `/pedido/` | `fazer_pedido` | `views.fazer_pedido` | `GET`, `POST` | Exibe o formulário e processa criação de pedidos |
| `/confirmacao/<int:pedido_id>/` | `confirmacao` | `views.confirmacao_pedido` | `GET` | Exibe resumo do pedido confirmado |
| `/admin/` | — | `admin.site.urls` | `GET`, `POST` | Interface administrativa do Django |

### Detalhamento das Views

#### `catalogo(request)`
- Consulta `Produto.objects.filter(disponivel=True)`.
- Renderiza `produtos/catalogo.html` passando `{'produtos': produtos}`.

#### `fazer_pedido(request)`
- Carrega `produtos = Produto.objects.filter(disponivel=True)`.
- Em requisições **`GET`**: renderiza `produtos/pedido.html` com `{'produtos': produtos}`.
- Em requisições **`POST`**:
  1. Extrai e limpa `cliente` e `telefone` (`.strip()`), além de `produto` (`produto_id`).
  2. Converte `quantidade` para `int`, tratando `TypeError` e `ValueError` com `0`.
  3. Valida se `cliente` e `telefone` não estão vazios e se `quantidade >= 1`. Caso falhe, re-renderiza `produtos/pedido.html` com `erro = 'Preencha todos os campos corretamente.'`.
  4. Busca o produto com `get_object_or_404(Produto, id=produto_id, disponivel=True)` (retorna HTTP 404 caso o ID seja inexistente ou o produto esteja indisponível).
  5. Calcula `total = produto.preco * quantidade`.
  6. Cria o registro via `Pedido.objects.create(...)`.
  7. Redireciona para a rota `'confirmacao'` passando `pedido_id=pedido.id`.

#### `confirmacao_pedido(request, pedido_id)`
- Busca `pedido = get_object_or_404(Pedido, id=pedido_id)`.
- Renderiza `produtos/confirmacao.html` com `{'pedido': pedido}`.

### Fluxo de Pedido

```mermaid
sequenceDiagram
    actor C as Cliente
    participant V as Views (produtos)
    participant DB as SQLite (db.sqlite3)

    C->>V: GET /
    V->>DB: Produto.objects.filter(disponivel=True)
    DB-->>V: Lista de produtos disponíveis
    V-->>C: catalogo.html

    C->>V: GET /pedido/
    V->>DB: Produto.objects.filter(disponivel=True)
    V-->>C: pedido.html

    C->>V: POST /pedido/ (cliente, telefone, produto, quantidade)
    alt Campos inválidos ou quantidade < 1
        V-->>C: pedido.html com mensagem de erro
    else Dados válidos
        V->>DB: get_object_or_404(Produto, id=produto_id, disponivel=True)
        V->>DB: Pedido.objects.create(..., total=preco * quantidade)
        DB-->>V: Pedido criado (pedido.id)
        V-->>C: Redirect -> /confirmacao/<pedido.id>/
        C->>V: GET /confirmacao/<pedido.id>/
        V->>DB: get_object_or_404(Pedido, id=pedido_id)
        V-->>C: confirmacao.html (resumo + total)
    end
```

---

## 7. Templates e Estilização

Todos os templates definem `lang="pt-br"`, usam `{% load static %}` e carregam `produtos/style.css`.

### Templates (`produtos/templates/produtos/`)
- **`catalogo.html`**: cabeçalho com título *"Padaria Artesanal"* e botão/link para `{% url 'fazer_pedido' %}`; grid de cards (`.lista-produtos` / `.card-produto`) com nome, descrição e preço dos produtos, ou fallback *"Nenhum produto disponível."* quando vazio.
- **`pedido.html`**: formulário `POST` com proteção `{% csrf_token %}`, exibição condicional de `{{ erro }}`, inputs para `cliente` (`text`), `telefone` (`text`), `produto` (`select` com opções disponíveis) e `quantidade` (`number`, `min="1"`), além de link de retorno para `{% url 'catalogo' %}`.
- **`confirmacao.html`**: exibe ícone de sucesso (`✓`), mensagem de confirmação, bloco `.resumo-pedido` com `pedido.id`, `pedido.produto.nome`, `pedido.quantidade`, `pedido.produto.preco` e `pedido.total`, e link de retorno para `{% url 'catalogo' %}`.
- **`catalogo_backup.html`**: template legado mais simples (sem cards e sem `<meta name="viewport">`), não referenciado por nenhuma view.

### CSS (`produtos/static/produtos/style.css`)
- Reset global (`margin: 0; padding: 0; box-sizing: border-box;`).
- Paleta terrosa/artesanal: fundo `#f7f1e8`, texto principal `#3e2b20`, cabeçalhos `#70452a`, botões `#8b5e3c` (hover `#5e3b27`) e destaque `#f1d6b8`.
- Grid responsivo para o catálogo (`grid-template-columns: repeat(auto-fit, minmax(220px, 1fr))`), cards centralizados com `max-width: 500px` para pedido/confirmação, e estilização específica para `.mensagem-erro` e `.icone-sucesso`.

---

## 8. Painel Administrativo (`produtos/admin.py`)

- **`Produto`**: registrado com `admin.site.register(Produto)` usando a interface padrão do Django Admin.
- **`Pedido`**: registrado via `@admin.register(Pedido)` com a classe `PedidoAdmin`, exibindo as colunas:
  - `list_display = ('cliente', 'produto', 'quantidade', 'total', 'status', 'data')`

---

## 9. Como Executar o Projeto Localmente

No PowerShell (Windows), a partir da pasta `C:\Users\Adm\padaria`:

1. **Ativar o ambiente virtual:**
   ```powershell
   .\.venv\Scripts\Activate.ps1
   ```
2. **Aplicar migrações (se necessário):**
   ```powershell
   python manage.py migrate
   ```
3. **Criar um superusuário para acessar o `/admin/` (opcional, caso ainda não exista):**
   ```powershell
   python manage.py createsuperuser
   ```
4. **Iniciar o servidor de desenvolvimento:**
   ```powershell
   python manage.py runserver
   ```
5. **Acessar no navegador:**
   - Catálogo: `http://127.0.0.1:8000/`
   - Novo Pedido: `http://127.0.0.1:8000/pedido/`
   - Django Admin: `http://127.0.0.1:8000/admin/`

---

## 10. Pontos de Atenção e Melhorias Identificadas no Código

Durante a análise do código-fonte atual, foram observados os seguintes pontos técnicos:

1. **Campo `Pedido.status`:** em [models.py](produtos/models.py#L21), `status = models.CharField(max_length=10)` não possui `default` nem `blank=True`, e a view `fazer_pedido` em [views.py](produtos/views.py#L42-L48) não passa `status` ao chamar `Pedido.objects.create(...)` (resultando em string vazia `''` no SQLite, o que pode impedir edição/salvamento no Admin sem preencher manualmente o campo). Definir `default='Pendente'` e `choices` é recomendável.
2. **Localização (`settings.py`):** as páginas estão em português (`pt-br`), mas `LANGUAGE_CODE` está como `'en-us'` e `TIME_ZONE` como `'UTC'` em [settings.py](config/settings.py#L106-L108). Alterar para `'pt-br'` e `'America/Sao_Paulo'` alinharia mensagens de erro, formatação numérica e datas.
3. **Segurança para produção (`settings.py`):** `SECRET_KEY` está exposta no código e `DEBUG = True` com `ALLOWED_HOSTS = []`. Antes de qualquer deploy, essas configurações devem ser movidas para variáveis de ambiente.
4. **Importações redundantes em `views.py`:** [views.py](produtos/views.py#L1-L13) importa `Model` (não utilizado) e reimporta `render`, `Produto` e `Pedido` na linha 12-13.
5. **Testes automatizados:** [tests.py](produtos/tests.py) ainda não contém testes unitários ou de integração para modelos e views.
6. **Arquivo legado:** [catalogo_backup.html](produtos/templates/produtos/catalogo_backup.html) não é utilizado pelas views e pode ser removido ou movido caso não seja mais necessário.
