# Padrões de Testes (Pytest) e Revisão Local (Pre-commit)

Este documento define a estratégia de testes automatizados e o fluxo de Code Review local antes de cada commit. O objetivo é blindar o repositório contra códigos mal formatados, sem tipagem ou sem testes funcionais.

## 1. Padrão de Testes Automatizados (`pytest`)

O ERP utiliza `pytest` como framework de testes principal, integrado ao ecossistema Django via `pytest-django`.

### 1.1. Estrutura de Arquivos de Teste
Cada Django App deve conter sua própria pasta `tests/` contendo arquivos modulares separados por responsabilidade. Exemplo para o app `rh`:
```text
rh/
└── tests/
    ├── __init__.py
    ├── test_models.py       # Testes de regras de negócio e validações
    ├── test_views.py        # Testes de renderização de telas e permissões
    └── test_services.py     # Testes do motor de apontamento/snapshot
```

### 1.2. Regras de Escrita de Testes
* **Banco de Dados Isolado:** Use o decorator `@pytest.mark.django_db` para testes que interagem com os modelos.
* **Fixtures do Pytest:** Utilize *fixtures* centralizadas em um arquivo `conftest.py` na raiz do projeto para instanciar usuários comuns (`OWNER`, `ENGENHEIRO`, `OPERACIONAL`) e projetos base.
* **Padrão AAA (Arrange, Act, Assert):** Prepare os dados, execute a ação do sistema e faça a validação do resultado de forma explícita.

---

## 2. Revisor de Código Local Automático (Pre-commit Hook)

Para fazer a análise automática do código **antes** de você executar o comando `git commit`, utilizamos o framework `pre-commit`. Ele impede o commit se o código falhar nas regras estabelecidas.

### 2.1. Arquivo de Configuração Base (`.pre-commit-config.yaml`)
Crie este arquivo na raiz do seu projeto para instruir o revisor local:

```yaml
repos:
  # 1. Limpeza básica e sintaxe
  - repo: https://github.com
    rev: v4.6.0
    hooks:
      - id: check-yaml
      - id: end-of-file-fixer
      - id: trailing-whitespace

  # 2. Revisor de Estilo (PEP 8) e Formatação Automática
  - repo: https://github.com
    rev: 24.4.2
    hooks:
      - id: black

  # 3. Análise Estática de Erros e Imports Órfãos
  - repo: https://github.com
    rev: 7.0.0
    hooks:
      - id: flake8
        additional_dependencies: [flake8-docstrings]
        args: [--max-line-length=119]

  # 4. Verificador de Segurança de Código (Gatilhos de Brechas)
  - repo: https://github.com
    rev: 1.7.8
    hooks:
      - id: bandit
        args: ["-iii", "-ll"]
```

### 2.2. Como ativar o Revisor Local no seu computador
Sempre que iniciar o ambiente do projeto do zero, execute estes dois comandos no seu terminal:
1. Instale o pacote: `pip install pre-commit`
2. Instale o gatilho no Git: `pre-commit install`

A partir deste momento, sempre que você rodar `git commit -m "feat: login por email"`, o revisor local entrará em ação avaliando os arquivos modificados. Se houver falhas de segurança ou estilo, o commit é abortado automaticamente para correção.
