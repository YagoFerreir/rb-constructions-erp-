# Relatório de Desenvolvimento: RB Gestão
**Data:** 30 de Abril de 2026
**Status Atual:** Estável / Fase 4 Concluída (Operacional e Financeiro Integrados)

---

## 1. Visão Geral do Projeto
O **RB Gestão** é um sistema web desenvolvido sob medida para a gestão unificada de uma construtora. O principal objetivo do software é centralizar e automatizar as três principais engrenagens do negócio: **Obras (Projetos)**, **Funcionários (Operacional)** e **Fluxo de Caixa (Financeiro)**.

O sistema foi desenhado para ser rápido, visualmente moderno e livre de burocracias, focando em automações cruzadas (ex: quando um funcionário é pago, a despesa é gerada automaticamente no financeiro).

---

## 2. Stack Tecnológico
Para garantir agilidade de desenvolvimento e um sistema leve, a seguinte arquitetura foi estabelecida:
* **Backend:** Python com framework Flask.
* **Banco de Dados:** SQLite (com suporte para migração futura via SQLAlchemy / Alembic).
* **Frontend:** HTML5 renderizado pelo Jinja2, utilizando **Tailwind CSS** para estilização responsiva e moderna, e **Alpine.js** para reatividade leve (modais, transições, formulários dinâmicos) sem a necessidade de frameworks pesados de JavaScript puro.
* **Autenticação:** Flask-Login com hash de senhas via Bcrypt.

---

## 3. Linha do Tempo e Módulos Implementados

### Etapa 1: Fundação e Estrutura 
A primeira fase focou em montar a espinha dorsal do sistema.
* Configuração do banco de dados e migrações (Alembic).
* Criação do sistema de Autenticação (Login seguro).
* Construção do Layout Base (Menu lateral, cabeçalho, responsividade).
* Definição do Dashboard Inicial contendo os cartões de métricas principais (Obras Ativas, Funcionários Ativos, Saldo Geral).

### Etapa 2: Módulo de Obras (Projetos)
A espinha dorsal operacional da construtora. Foi construído um sistema completo para cadastrar e acompanhar o andamento de cada projeto.
* **CRUD Completo:** Criação, leitura, edição e exclusão de obras, com travas de segurança para não excluir obras que já possuam vínculos financeiros.
* **Plano de Recebimento (Contas a Receber):** Funcionalidade para parcelar o valor do contrato. O sistema gera automaticamente as parcelas esperadas.
* **Baixa de Parcelas:** Ao confirmar o recebimento de uma parcela, o sistema automaticamente gera uma transação de *Receita* no módulo financeiro.
* **Gestão de Serviços:** Criação de um Checklist dinâmico de serviços ("Alvenaria", "Fundação", etc) com opção de adição de "Serviços Extras" precificados.
* **Dashboard da Obra (P&L):** Visão centralizada mostrando o Lucro/Prejuízo exato daquela obra em tempo real (Receitas Totais - Despesas Totais).
* **Toggle Status:** Opção ágil de "Finalizar Obra" / "Reativar Obra" com um clique.

### Etapa 3: Módulo de Funcionários e Diárias
Controle estrito da mão de obra, visando evitar falhas de pagamento e controle de dias trabalhados.
* **Cadastro:** Registro de funcionários com cargo e valor de diária base.
* **Registro de Diárias:** Interface com calendário (Flatpickr) para selecionar múltiplos dias trabalhados de uma vez, definindo se foi dia "Inteiro" ou "Meio Dia".
* **Controle de Saldo Pessoal:** O sistema calcula automaticamente o quanto a construtora deve a cada funcionário com base nas diárias não pagas.
* **Registro de Pagamento (FIFO):** Ao realizar o pagamento do funcionário, o sistema dá baixa nas diárias mais antigas, zera o saldo devedor do funcionário e **lança automaticamente a despesa** no módulo financeiro geral, vinculando-a à categoria de "Pagamento de Pessoal".

### Etapa 4: Módulo Financeiro
O coração administrativo do sistema. Centraliza tudo o que entra e sai.
* **Dashboard Financeiro:** Resumo de Saldo em Caixa, Receitas no Mês, Despesas no Mês e a listagem do "Top 5 Maiores Despesas".
* **Categorias:** CRUD de categorias financeiras (ex: Combustível, Alimentação, Materiais) para classificação de despesas.
* **Extrato e Lançamentos Avulsos:** Possibilidade de lançar compras de materiais ou pagamentos de contas avulsas.
* **Filtros Avançados:** Filtros de transações por Mês, Categoria, Tipo (Receita/Despesa) e Vínculo com Obra.
* **Formatação Brasileira:** Implementação de um filtro global no sistema inteiro para exibir a moeda no padrão nacional (Ex: `R$ 15.200,50`).

---

## 4. Diferenciais Arquiteturais e Automações (O que faz o sistema ser inteligente)
O principal diferencial construído até aqui é a **ausência de retrabalho manual**:
1. O dono da construtora não precisa lançar que "pagou o pedreiro" na aba de funcionários e depois ir na aba do financeiro lançar "despesa com pedreiro". O pagamento do funcionário gera a despesa sozinho.
2. O recebimento do cliente não precisa ser lançado duas vezes. Dar a baixa na parcela da obra já injeta o dinheiro no Saldo Geral.
3. O Lucro da Obra se monta sozinho. Qualquer material comprado e associado a uma obra, ou parcela recebida, calibra o P&L da obra instantaneamente.

---

## 5. Status Atual e Próximos Passos
**Onde estamos agora:** O sistema encontra-se 100% funcional no escopo Operacional e Financeiro básico. Todos os botões do Dashboard estão interligados, os cálculos de float/decimals estão precisos, e a interface foi lapidada.

**Possíveis Próximos Passos (Backlog):**
1. Geração de Relatórios em PDF (Ex: Ficha de pagamento semanal do funcionário).
2. Hospedagem na Nuvem (Deploy em plataformas como Railway/Render para acesso via celular).
3. Gestão de Imagens/Arquivos (Upload de recibos e fotos do andamento da obra).
