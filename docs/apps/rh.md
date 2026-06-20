# Especificação Técnica: App `rh` (Recursos Humanos e Apontamento)

Este documento detalha a implementação do módulo `rh`, responsável pelo cadastro de colaboradores, alocação em obras e o motor de apontamento de diárias operacionais. Este módulo depende diretamente de `core` (`M1`) e requer `obras` (`M2`) para realizar a alocação de custos em campo.

## 1. Modelagem de Dados (Banco de Dados)

Os modelos devem garantir a rastreabilidade do trabalhador no canteiro e blindar o histórico financeiro contra alterações retroativas de salários ou taxas de diárias.

### 1.1. Modelo `Colaborador`
* **`nome`** (`models.CharField`, max_length=150): Nome completo do funcionário.
* **`cpf`** (`models.CharField`, max_length=14, unique=True): Validação de máscara e dígitos.
* **`cargo`** (`models.CharField`, max_length=100): Ex: "Pedreiro", "Servente", "Mestre de Obras".
* **`tipo_vinculo`** (`models.CharField`, max_length=20): Choices: `CLT`, `TERCEIRIZADO`, `DIARISTA`.
* **`valor_diaria_padrao`** (`models.DecimalField`, max_length=10, decimal_places=2): Valor base de custo por dia trabalhado para fins de orçamento e projeção.
* **`is_active`** (`models.BooleanField`, default=True): Soft delete para demissão ou encerramento de contrato.

### 1.2. Modelo `ApontamentoDiario` (`M3.1`)
* **`colaborador`** (`models.ForeignKey('Colaborador', on_delete=models.PROTECT)`): Impede deletar o colaborador se ele tiver histórico de pontos.
* **`projeto`** (`models.ForeignKey('obras.Projeto', on_delete=models.PROTECT)`): A obra onde o serviço foi prestado naquele dia específico (essencial para o DRE por Obra).
* **`data_apontamento`** (`models.DateField`): O dia do trabalho realizado.
* **`presenca`** (`models.CharField`, max_length=20): Choices:
  * `INTEGRAL`: Trabalhou o dia todo (Custo: 100% da diária).
  * `MEIA`: Trabalhou meio período (Custo: 50% da diária).
  * `FALTA_JUSTIFICADA`: Não trabalhou, abonado (Custo: 0, mas registra histórico).
  * `FALTA`: Falta sem justificativa (Custo: 0).
* **`usuario_apontador`** (`models.ForeignKey('core.Usuario', on_delete=models.PROTECT)`): O usuário operacional que registrou o ponto.

### 1.3. O Campo Crítico de Blindagem (O Snapshot)
* **`valor_diaria_aplicado`** (`models.DecimalField`, max_length=10, decimal_places=2): **[OBRIGATÓRIO]** Guarda o valor exato em dinheiro custado naquele dia específico. Veja a regra no item 2.

---

## 2. Regra de Negócio: O Motor de Apontamento e Snapshot (`M3.1`)

A IA deve obrigatoriamente sobrescrever o método `save()` do modelo `ApontamentoDiario` (ou criar uma camada de serviço equivalente) para aplicar a seguinte regra lógica:

1. **Gatilho de Criação:** No momento em que o registro de ponto é inserido pela primeira vez, o sistema deve ler o `valor_diaria_padrao` atual do modelo `Colaborador`.
2. **Cálculo de Proporção:** Multiplica o valor lido pela fração correspondente à `presenca` (`INTEGRAL` = 1.0, `MEIA` = 0.5, `FALTA` = 0.0).
3. **Gravação Fixa:** O resultado calculado deve ser persistido permanentemente no campo `valor_diaria_aplicado`.
4. **Proteção Retroativa:** Se o salário do funcionário for reajustado na ficha de cadastro no futuro, o valor contido no campo `valor_diaria_aplicado` das datas passadas permanece intacto. Isso blinda os relatórios de custos consolidados da empresa.

---

## 3. Diretrizes de Interface (UI) - Tela de Lançamento em Lote

O apontamento de ponto no canteiro é feito de uma só vez para todos os funcionários alocados na obra. A IA deve prever um template Django que use Alpine.js para otimização de fluxo:

* **Grid/Tabela de Presença:** Uma lista vertical com todos os colaboradores ativos.
* **Seleção Rápida:** Um botão padrão "Marcar Todos como Integral" no topo para acelerar o processo do apontador de campo.
* **Validação de Data Duplicada:** O sistema deve impedir que o mesmo colaborador receba dois apontamentos na mesma data (Restrição única composta no banco: `unique_together = ['colaborador', 'data_apontamento']`).

---

## 4. Otimização de Consultas (Anti-N+1)

Para gerar o espelho de ponto ou a folha de pagamento de um período sem gargalos de banco de dados, o uso de junções é mandatório:
```python
# Consulta otimizada para fechamento de folha mensal
apontamentos_mes = ApontamentoDiario.objects.filter(
    data_apontamento__range=[data_inicio, data_fim]
).select_related('colaborador', 'projeto')
```
