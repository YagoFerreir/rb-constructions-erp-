# Especificação Técnica: App `suprimentos` (Engenharia de Custos)

Este documento detalha a implementação do módulo `suprimentos`, responsável pelo banco de insumos, a modelagem algorítmica da Composição de Custo Unitário (CCU) e o pipeline de importação massiva de planilhas via Pandas. Este módulo depende de `core` (`M1`) e serve de base para o motor de orçamentos (`M5.3`).

## 1. Modelagem de Dados (Banco de Dados)

A modelagem deve suportar a relação entre insumos brutos e as composições que os agrupam para formar os preços dos serviços da construção.

### 1.1. Modelo `Insumo`
* **`descricao`** (`models.CharField`, max_length=255): Nome do material ou mão de obra (Ex: "Cimento CP-II", "Areia Média", "Servente").
* **`unidade_medida`** (`models.CharField`, max_length=10): Sigla da unidade (Ex: "KG", "M3", "H", "UN").
* **`tipo_insumo`** (`models.CharField`, max_length=20): Choices: `MATERIAL`, `MAO_DE_OBRA`, `EQUIPAMENTO`.
* **`preco_unitario`** (`models.DecimalField`, max_length=12, decimal_places=4): Preço base do insumo. *Atenção:* Requer 4 casas decimais para alta precisão em compras de grande volume.

### 1.2. Modelo `ComposicaoCusto` (CCU)
* **`codigo_servico`** (`models.CharField`, max_length=50, unique=True): Identificador (Ex: "SINAPI-87529").
* **`descricao_servico`** (`models.TextField`): O que o serviço contempla (Ex: "Alvenaria de vedação com bloco cerâmico").
* **`unidade_servico`** (`models.CharField`, max_length=10): Unidade do serviço finalizado (Ex: "M2", "M3").

### 1.3. Modelo `ItemComposicao` (Tabela Intermediária / Relacionamento M2M)
Une os insumos necessários para realizar 1 unidade do serviço da `ComposicaoCusto`.
* **`composicao`** (`models.ForeignKey('ComposicaoCusto', on_delete=models.CASCADE, related_name='itens')`).
* **`insumo`** (`models.ForeignKey('Insumo', on_delete=models.PROTECT)`).
* **`coeficiente`** (`models.DecimalField`, max_length=12, decimal_places=6): A quantidade exata do insumo usada para fazer 1 unidade do serviço (Ex: 0.050000 de saco de cimento para 1 M2 de reboco). Requer 6 casas decimais.

---

## 2. Pipeline de Ingestão via Pandas (`M5.1` - ETL)

Para popular o banco de dados sem digitação manual, o sistema terá um motor de importação de arquivos `.xlsx` ou `.csv` (como tabelas SINAPI/ORSE). A IA deve implementar um serviço isolado em Python utilizando a biblioteca `pandas`:

1. **Upload do Arquivo:** O usuário (`ADMIN`) envia a planilha pela interface.
2. **Processamento em Memória:** O Pandas lê o arquivo estruturado.
3. **Validação e Limpeza (Data Cleaning):**
   * Remove linhas com campos críticos vazios (`descricao`, `preco_unitario`).
   * Força a conversão do preço para numérico float/decimal limpando símbolos de moeda (Ex: "R\$ 5,50" -> 5.50).
4. **Persistência em Lote (Bulk Insert):** Para evitar sobrecarga de transações no PostgreSQL, a IA deve utilizar `Insumo.objects.bulk_create()` em vez de salvar linha por linha dentro de um loop `for`.

---

## 3. Lógica do Algoritmo de Cálculo da CCU (`M5.2`)

O preço de venda ou custo de uma `ComposicaoCusto` não é estático no banco; ele é a **soma ponderada** dos seus itens em tempo real. A IA deve expor uma propriedade dinâmica (utilizando o decorator `@property`) ou método no modelo `ComposicaoCusto`:

* **Fórmula do Cálculo:** `Custo Total do Serviço = Somatório de (Item.coeficiente * Item.insumo.preco_unitario)`
* *Exemplo prático de implementação esperada para a IA:*
  ```python
  @property
  def custo_total(self):
      # Otimizado com prefetch_related para evitar múltiplas queries na tabela de insumos
      itens = self.itens.select_related('insumo')
      return sum(item.coeficiente * item.insumo.preco_unitario for item in itens)
  ```

---

## 4. Diretrizes de Interface (UI)

A tela de visualização de uma CCU deve ser analítica, assemelhando-se a uma planilha de engenharia clássica:
* **Tabela de Itens:** Exibir colunas claras de "Insumo", "Tipo", "Unidade", "Coeficiente", "Preço Unit." e "Custo Parcial (Coeficiente x Preço)".
* **Rodapé Destacado:** Um card flutuante no final da página exibindo o custo total somado do serviço em tempo real.
