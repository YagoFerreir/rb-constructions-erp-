# Especificação Técnica: App `core` (Fundação e Segurança)

Este documento detalha a implementação do módulo `core`, responsável pela autenticação, gerenciamento de usuários customizados e controle de acesso baseado em funções (RBAC). Este módulo é o Blocker Global (`M1`) e base para todos os outros Apps do ERP RB Gestão.

## 1. Modelo de Usuário Customizado (`CustomUserModel`)

Para permitir o login via e-mail e flexibilidade de campos, o Django `AbstractUser` padrão deve ser substituído.

### 1.1. Atributos do Modelo (`Usuario`)
* **`email`** (`models.EmailField`): *Unique=True*. Campo primário de autenticação (substitui o `username`).
* **`nome_completo`** (`models.CharField`, max_length=150): Nome legível do usuário.
* **`telefone`** (`models.CharField`, max_length=20, blank=True, null=True): Para contato direto com o operador/campo.
* **`role`** (`models.CharField`, max_length=20): Define o nível de acesso no sistema através de escolhas engessadas (*Choices*).
* **`is_active`** (`models.BooleanField`, default=True): Controle de bloqueio de conta (Soft Delete).
* **`is_staff`** (`models.BooleanField`, default=False): Permissão para acessar o painel administrativo do Django.
* **`date_joined`** (`models.DateTimeField`, auto_now_add=True): Data de criação da conta.

### 1.2. Gerenciador Customizado (`CustomUserManager`)
Deve herdar de `BaseUserManager` e redefinir os métodos:
* `create_user(email, password, **extra_fields)`: Normaliza o e-mail, define `is_staff=False` por padrão e encripta a senha com `set_password()`.
* `create_superuser(email, password, **extra_fields)`: Força `is_staff=True`, `is_superuser=True` e define a `role` automaticamente como `OWNER`.

---

## 2. Controle de Acesso Baseado em Funções (RBAC)

O sistema não utilizará os grupos padrão do Django de forma manual nas views. O controle será centralizado na propriedade `role` do usuário utilizando os seguintes níveis:

| Role (Código) | Nome Comercial | Escopo de Acesso (Visão Macro) |
| :--- | :--- | :--- |
| `OWNER` | Dono da Empresa | Acesso total irrestrito (Configurações, faturamento, deleção de dados). |
| `ADMIN` | Administrador / Engenheiro | Gestão de obras, contratos, RH, lançamentos financeiros e suprimentos. |
| `OPERACIONAL` | Apontador / Mestre | Acesso mobile focado: Registro de RDO e inclusão de ponto diário. Não visualiza o financeiro global. |

### 2.1. Regra de Negócio Prática para Bloqueio
Toda View ou lógica de negócios que exija restrição deve validar a role do usuário. 
* *Exemplo de Mixin/Decorator esperado:* `UserPassesTestMixin` ou validação direta `request.user.role == 'OPERACIONAL'`.

---

## 3. Customização do Django Admin

O painel administrativo do Django será a interface oficial do `OWNER` e do `ADMIN` para auditoria bruta de dados e correções emergenciais na Fase 1.

* **Filtros Obrigatórios:** Filtrar usuários por `role` e `is_active`.
* **Campos de Busca:** Buscar por `email` e `nome_completo`.
* **Visualização em Lista:** Exibir `email`, `nome_completo`, `role`, `is_active` e `date_joined`.
* **Segurança:** A senha nunca deve ser exibida em texto limpo no admin (utilizar o formulário nativo `UserChangeForm`).

---

## 4. Estrutura de Pastas Esperada para o App

Quando o código for gerado, o layout interno de `apps/core/` deve seguir:
```text
core/
├── management/
│   └── commands/       # Scripts de criação inicial de roles/superusers se necessário
├── migrations/         # Histórico de alterações do banco de dados
├── templates/core/     # Telas de Login, Recuperação de Senha e Perfil (Tailwind CSS)
├── admin.py            # Customização do painel administrativo
├── apps.py             # Configuração do nome do App Django
├── managers.py         # Lógica do CustomUserManager
├── models.py           # Definição do CustomUserModel e Roles
└── views.py            # Controladores de Login/Logout e Session Handling
```
