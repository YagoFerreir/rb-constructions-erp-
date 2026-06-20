# Especificação Técnica: App `financeiro` (Fluxo de Caixa e DRE)

Este documento detalha a implementação do módulo `financeiro`. Ele é o ponto de convergência de custos do ERP, responsável pelo Plano de Contas, controle de lançamentos (Receitas/Despesas), automação de pagamentos via RH e o cálculo analítico do demonstrativo de resultado por obra (DRE). Depende diretamente de `core` (`M1`), `obras` (`M2`) e `rh` (`M3.1`).

## 1. Modelagem de Dados (Banco de Dados)

Os modelos devem garantir consistência contábil rígida com conformidade ACID, impedindo flutuações ou deleções órfãs de registros monetários.

### 1.1. Modelo `PlanoContas` (Categorização)
* **`codigo`** (`models.CharField`, max_length=20, unique=True): Código estruturado (Ex: "1.0" para Receitas, "2.1" para Custos Operacionais, "2.1.1" para Mão de Obra).
* **`nome`** (`models.CharField`, max_length=100): Descrição da categoria (Ex: "Folha de Pagamento", "Compra de Materiais").
* **`tipo`** (`models.CharField`, max_length=10): Choices: `RECEITA`, `DESPESA`.

### 1.2. Modelo `LancamentoFinanceiro` (Transações Base)
* **`projeto`** (`models.ForeignKey('obras.Projeto', on_delete=models.PROTECT)`): Amarração obrigatória para apuração de lucro local por canteiro.
* **`plano_contas`** (`models.ForeignKey('PlanoContas', on_delete=models.PROTECT)`).
* **`descricao`** (`models.CharField`, max_length=255): Histórico da transação.
* **`valor_total`** (`models.DecimalField`, max_length=12, decimal_places=2): O valor bruto acordado do título.
* **`valor_pago`** (`models.DecimalField`, max_length=12, decimal_places=2, default=0.00): O montante já amortizado pelo caixa.
* **`status`** (`models.CharField`, max_length=20, default='ABERTO'): Choices: `ABERTO`, `PARCIAL`, `PAGO`, `CANCELADO`.
* **`data_vencimento`** (`models.DateField`).
* **`data_pagamento`** (`models.DateField`, blank=True, null=True).

---

## 2. Automação e Integrações de Gatilho (`M4.1`)

O sistema deve automatizar despesas para evitar digitação duplicada. A IA deve expor uma camada de serviço (Service Layer) ou escuta de sinais (`django.db.models.signals.post_save`) para o seguinte evento:

* **Gatilho de Fechamento de Ponto (RH):** Quando a equipe consolidar a folha ou os apontamentos de uma semana no app `rh`, o motor do sistema deve disparar uma rotina para criar um `LancamentoFinanceiro` automático do tipo `DESPESA` no app `financeiro`.
* **Atributos Automáticos:** O lançamento deve herdar o `projeto_id` correspondente à obra onde os operários trabalharam, o plano de contas específico de "Mão de Obra de Campo" e o `valor_total` igual ao somatório do campo `valor_diaria_aplicado` daquele período.

---

## 3. Lógica Algorítmica de Pagamentos em Ordem Cronológica (FIFO)

Para amortizações e baixas de faturas que aceitem pagamentos em parcelas soltas, o sistema deve adotar uma esteira de liquidação em ordem cronológica de vencimento para evitar juros e inadimplência de títulos antigos:

1. Ao receber um montante financeiro em lote para abater dívidas de um fornecedor, o algoritmo deve listar todos os `LancamentoFinanceiro` em aberto daquele fornecedor ordenados por `data_vencimento ASC`.
2. O saldo disponível deve quitar integralmente o primeiro título.
3. Se houver sobra, o algoritmo atualiza o status do primeiro título para `PAGO`, calcula o resíduo e aplica o saldo restante no título subsequente (atualizando-o para `PARCIAL` ou `PAGO`), repetindo o ciclo até o dinheiro enviado zerar.

---

## 4. O Motor do DRE / Lucratividade por Obra (`M4.2`)

A visão analítica de resultado (Demonstrativo do Resultado do Exercício) cruza receitas e despesas associadas a um ID de obra específico. A IA deve construir uma query altamente otimizada baseada em agregações para alimentar essa view:

```python
from django.db.models import Sum, Q

def obter_dre_obra(projeto_id):
    # Agrega receitas e despesas em uma única consulta ao banco de dados
    resultado = LancamentoFinanceiro.objects.filter(
        projeto_id=projeto_id
    ).exclude(
        status='CANCELADO'
    ).aggregate(
        total_receitas=Sum('valor_pago', filter=Q(plano_contas__tipo='RECEITA')),
        total_despesas=Sum('valor_pago', filter=Q(plano_contas__tipo='DESPESA'))
    )
    
    receitas = resultado['total_receitas'] or 0.00
    despesas = resultado['total_despesas'] or 0.00
    lucro_prejuizo = receitas - despesas
    
    return {
        'receitas': receitas,
        'despesas': despesas,
        'lucro_prejuizo': lucro_prejuizo,
        'margem_lucro': (lucro_prejuizo / receitas * 100) if receitas > 0 else 0
    }
```

---

## 5. Diretrizes de Interface (UI)

O painel financeiro exige densidade de informações em telas desktop para a conferência do engenheiro ou dono da empresa:
* **Filtros Dinâmicos:** Filtros rápidos por Obra, Categoria do Plano de Contas e Status do pagamento.
* **Alertas Visuais:** Títulos vencidos e não pagos com o status `ABERTO` devem ficar marcados em vermelho forte utilizando classes utilitárias do Tailwind CSS (`text-red-600 bg-red-50`).
