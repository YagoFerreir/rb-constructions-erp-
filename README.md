# RB Gestão - ERP de Gestão de Obras

O **RB Gestão** é um ERP de nível corporativo focado na gestão física, financeira e operacional de canteiros de obras. O sistema foi arquitetado para garantir alta coesão, modularidade rígida e segurança de dados nativa.

Este repositório foi estruturado utilizando metodologias de documentação em Markdown para guiar o desenvolvimento através de IA (Inteligência Artificial) de forma segura, replicável e baseada em boas práticas de engenharia de software.

---

## 🏗️ Estrutura do Projeto e Documentação

Toda a inteligência e especificações do sistema estão fatiadas de forma modular no diretório `docs/`. **Antes de codificar qualquer funcionalidade, a IA ou o desenvolvedor deve ler os arquivos correspondentes**:

```text
📂 raiz-do-projeto/
├── 📄 README.md              # Este manual de inicialização e comandos
├── 📄 .pre-commit-config.yaml # Configuração do revisor de código local
├── 📂 docs/
│   ├── 📄 ARCHITECTURE.md    # Diretrizes arquiteturais, padrões Django, ORM e UI
│   ├── 📄 ENG_CONSTRUTOR.md  # Perfil e regras da IA revisora (Code Reviewer)
│   ├── 📄 TESTS_AND_PRECOMMIT.md # Padrão de testes (Pytest) e hooks do Git
│   └── 📂 apps/
│       ├── 📄 core.md        # [M1] Autenticação, CustomUserModel e RBAC
│       ├── 📄 obras.md       # [M2] Cadastro de Projetos, Contratos e RDO (AWS S3)
│       ├── 📄 rh.md          # [M3] Funcionários e Motor de Apontamento/Snapshot
│       ├── 📄 suprimentos.md # [M5] Ingestão via Pandas e Cálculo de CCU
│       └── 📄 financeiro.md  # [M4] Fluxo de Caixa, Lógica FIFO e DRE por Obra
```

---

## 🛠️ Stack Tecnológica

* **Backend:** Python 3.12+ / Django Framework
* **Banco de Dados:** PostgreSQL (Neon DB / Supabase em produção)
* **Frontend:** Django Templates + Tailwind CSS + Alpine.js (Server-Side Rendering)
* **Armazenamento de Mídia:** AWS S3 (via Presigned URLs)
* **Framework de Testes:** Pytest / Pytest-Django
* **Análise Estática Local:** Pre-commit (Black, Flake8, Bandit)

---

## 🚀 Como Inicializar o Ambiente de Desenvolvimento

Siga os passos abaixo no seu terminal para configurar o ambiente local a partir do zero.

### 1. Clonar o Repositório e Entrar na Pasta
```bash
git clone https://github.com
cd rb-gestao
```

### 2. Criar e Ativar o Ambiente Virtual (Virtualenv)
```bash
# No Linux/macOS:
python3 -m venv venv
source venv/bin/activate

# No Windows (Prompt de Comando):
python -m venv venv
venv\Scripts\activate
```

### 3. Instalar as Dependências do Projeto
```bash
pip install -r requirements.txt
```
*(Nota: O arquivo `requirements.txt` deve conter: django, psycopg2-binary, django-tailwind, boto3, pandas, openpyxl, pytest, pytest-django, pre-commit, black, flake8, bandit).*

### 4. Ativar o Revisor de Código Local (Pre-commit Hook)
Isso ativa a verificação automatizada antes de cada `git commit`:
```bash
pre-commit install
```

### 5. Rodar as Migrações do Banco de Dados
```bash
python manage.py migrate
```

### 6. Criar o Primeiro Usuário Administrador (Dono/Owner)
```bash
python manage.py createsuperuser
```

### 7. Iniciar o Servidor Local
```bash
python manage.py runserver
```
O sistema estará acessível em `http://127.0.0`.

---

## 🧪 Executando os Testes Automatizados

O projeto utiliza o `pytest`. Nenhuma funcionalidade é considerada concluída se os testes estiverem falhando ou sem cobertura. Para rodar a suíte completa de testes, utilize o comando:

```bash
pytest
```

---

## 🤖 Instrução para Desenvolvimento com IA

Sempre que abrir um novo chat com uma Inteligência Artificial para gerar códigos ou criar novas telas deste ERP, **inicie a conversa fornecendo o contexto com o seguinte prompt**:

> *"Você atuará no desenvolvimento do ERP RB Gestão seguindo o perfil de revisor técnico descrito em `docs/ENG_CONSTRUTOR.md`. Leia os padrões globais em `docs/ARCHITECTURE.md` e a especificação do módulo em [Caminho do arquivo, ex: docs/apps/core.md]. Com base nesses documentos, execute a seguinte tarefa: [Descreva o que deseja codificar]."*
