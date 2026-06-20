# Plano de Desenvolvimento de Software (PDS)
**Projeto:** ERP de Gestão de Obras (RB Gestão)
**Fase:** Planejamento Arquitetural e Setup Inicial

---

## 1. DEFINIÇÃO DA STACK E OBJETIVOS

A transição de um escopo inicial de apontamento para um ERP completo exige uma fundação arquitetural robusta. A escolha das tecnologias abaixo foi balizada por três pilares: alta coesão, escalabilidade modular e segurança nativa.

### 1.1. Arquitetura e Stack Tecnológica
* **Backend (Lógica e Regras de Negócio): Python 3.12 + Django.** 
  * *Justificativa:* O ecossistema *batteries-included* do Django fornece o ORM mais maduro do mercado Python, painel administrativo out-of-the-box e gerenciamento nativo de autenticação/permissões. A divisão mandatória em *Apps* (`core`, `obras`, `rh`, `suprimentos`, `financeiro`) impede o acoplamento excessivo do código e facilita a distribuição de tarefas na equipe.
* **Banco de Dados: PostgreSQL.**
  * *Justificativa:* Fundamental para manter a integridade referencial em cálculos complexos (como a Composição de Custo Unitário - CCU) e transações financeiras (ACID compliance). Suporta alta concorrência sem *locks* destrutivos.
* **Frontend (Interface do Usuário): Django Templates + Tailwind CSS + Alpine.js.**
  * *Justificativa:* Arquitetura Server-Side Rendering (SSR). Minimiza o *payload* transferido para o cliente, garantindo carregamento rápido em redes móveis instáveis (canteiros de obras). O Alpine.js fornece reatividade (modais, validações) sem o *overhead* de um framework SPA (React/Vue).
* **Infraestrutura e Armazenamento:** Railway/Render (App), Neon DB/Supabase (DB), AWS S3 (Storage).
  * *Justificativa:* Facilita a implementação de CI/CD (Continuous Integration/Continuous Deployment) e garante que o armazenamento de mídia (fotos do RDO) não onere o disco do servidor de aplicação.

### 1.2. Objetivos e Mapeamento de Escopo (WBS - Work Breakdown Structure)

**Macro 1: Fundação e Segurança (`core`)**
* *Micro 1.1:* Modelagem de usuários customizada (`CustomUserModel`) baseada em e-mail.
* *Micro 1.2:* Sistema de permissões baseadas em funções (RBAC - Role-Based Access Control) para Owner, Admin e Operacional.

**Macro 2: Gestão Operacional de Obras (`obras`)**
* *Micro 2.1:* Cadastro de Projetos, Clientes e Status de andamento.
* *Micro 2.2:* Relatório Diário de Obra (RDO) com registro de clima, descritivo e upload de fotos (integração AWS S3).
* *Micro 2.3:* Gestão de Contratos (vigência, valor acordado e aditivos).

**Macro 3: Recursos Humanos e Apontamento (`rh`)**
* *Micro 3.1:* Cadastro de colaboradores e gestão do histórico de cargos/diárias.
* *Micro 3.2:* Motor de apontamento de ponto (*snapshot* de valor para blindagem de histórico).

**Macro 4: Engenharia de Custos e Suprimentos (`suprimentos`)**
* *Micro 4.1:* Banco de Insumos e Composições de Custo Unitário (CCU).
* *Micro 4.2:* Motor de Orçamentos paramétricos de serviços.
* *Micro 4.3:* Script automatizado de ingestão de dados via planilhas (ETL utilizando a biblioteca `pandas`).

**Macro 5: Gestão Financeira (`financeiro`)**
* *Micro 5.1:* Plano de contas (Categorização de receitas e despesas).
* *Micro 5.2:* Motor de Pagamentos com lógica FIFO (First-In, First-Out) e geração de despesa automática.
* *Micro 5.3:* Conciliação por obra (DRE / *Profit & Loss*).

---

## 2. CRONOGRAMA ESTIMADO E MARCOS (MILESTONES)

O desenvolvimento seguirá uma metodologia ágil (Scrum/Kanban adaptado), dividido em Sprints quinzenais. O tempo total estimado para o MVP (Minimum Viable Product) faturável é de **12 semanas (6 Sprints)**.

| Fase / Sprint | Foco Arquitetural | Duração | Critérios de Aceite (DoD - Definition of Done) |
| :--- | :--- | :--- | :--- |
| **Fase 1** (Sprints 1 e 2) | Setup, Autenticação e `core` | 4 Semanas | Repositório estruturado; CI/CD configurado no Railway; Banco de dados em nuvem operando; Modelos de Usuário e Permissões mapeados; Painel Admin do Django customizado e acessível. |
| **Fase 2** (Sprint 3) | Módulos `obras` e `rh` | 2 Semanas | Usuário consegue cadastrar projetos e funcionários; RDO registrar dados e fazer upload de arquivos via *presigned URLs* para o S3; Apontamento de diárias operando com *snapshot* numérico ativo. |
| **Fase 3** (Sprint 4) | Módulo `financeiro` Base | 2 Semanas | CRUD de receitas e despesas operando; Pagamento de funcionário no módulo `rh` gerando automaticamente o evento de saída no fluxo de caixa; Gráficos de saldo funcional. |
| **Fase 4** (Sprint 5) | Engenharia de Custos (`suprimentos`) | 2 Semanas | Modelagem algorítmica da CCU concluída; Pipeline de ingestão via Pandas consumindo `.xlsx` com validação de dados limpos para o banco PostgreSQL. |
| **Fase 5** (Sprint 6) | Integração de Orçamentos e UAT | 2 Semanas | Sistema de orçamentos calculando custos totais a partir das medições; Testes de Aceitação do Usuário (UAT) iniciados; Refatoração de queries N+1 do ORM. Aprovação final para *Go-Live*. |

---

## 3. MAPA DE FLUXO E DEPENDÊNCIAS (TREE ARCHITECTURE)

A execução técnica deve seguir rigorosamente a árvore de dependências abaixo. A alocação de tarefas no *board* da equipe deve respeitar essa topologia. Pular a ordem das *issues* para adiantar frentes visuais sem o devido *backend* estruturado gerará retrabalho, dívida técnica imediata e ociosidade da equipe.

```text
[M0] SETUP DE INFRAESTRUTURA E AMBIENTE (Blocker Global)
 └── [M1] APP `core` (Modelagem de Usuários e Auth)
      │
      ├── [M2] APP `obras` (Cadastro Base de Projetos)
      │    ├── [M2.1] Gestão de Contratos (Depende de M2)
      │    └── [M2.2] Integração S3 para RDO (Depende de M2)
      │         │
      │         └── [M3] APP `rh` (Cadastro de Colaboradores) -> REQUER M2 (Obras) para locação
      │              └── [M3.1] Motor de Apontamento e Snapshot de Diárias
      │                   │
      │                   └── [M4] APP `financeiro` (Transações Base) -> REQUER M3.1 e M2
      │                        ├── [M4.1] Automação: Ponto de RH -> Despesa Financeira
      │                        └── [M4.2] Conciliação de DRE por Obra
      │
      └── [M5] APP `suprimentos` (Insumos Base) -> REQUER M1 (Usuários logados)
           ├── [M5.1] Motor de Importação Pandas (Ingestão de Dados)
           └── [M5.2] Modelagem de CCU (Depende de M5.1 populado)
                │
                └── [M5.3] Motor de Orçamentos Paramétricos -> REQUER M5.2 e M2 (Obras)
                     │
                     └── [M6] FATURAMENTO (Módulo Integrado)
                          └── [M6.1] Automação: Medição de Orçamento (M5.3) -> Receita Financeira (M4)