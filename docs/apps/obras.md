# Especificação Técnica: App `obras` (Gestão Operacional)

Este documento detalha a implementação do módulo `obras`, responsável pelo cadastro de projetos/clientes, gestão de contratos e o Relatório Diário de Obra (RDO) com armazenamento de mídia em nuvem. Este módulo depende diretamente do App `core` (`M1`).

## 1. Modelagem de Dados (Banco de Dados)

O banco de dados deve refletir a hierarquia operacional. Um projeto pertence a um cliente, e possui múltiplos contratos e múltiplos relatórios diários associados.

### 1.1. Modelo `Cliente`
* **`razao_social`** (`models.CharField`, max_length=200): Nome corporativo.
* **`cnpj`** (`models.CharField`, max_length=18, unique=True): Validação obrigatória de formato.
* **`contato_nome`** (`models.CharField`, max_length=100, blank=True): Nome do ponto de contato principal.

### 1.2. Modelo `Projeto` (A Obra)
* **`cliente`** (`models.ForeignKey('Cliente', on_delete=models.PROTECT)`): Bloqueia a exclusão do cliente se houver obras ativas.
* **`nome`** (`models.CharField`, max_length=150): Nome comercial da obra (Ex: "Edifício Bella Vista").
* **`endereco`** (`models.TextField`): Localização física do canteiro.
* **`status`** (`models.CharField`, max_length=20): Choices: `PLANEJAMENTO`, `EM_ANDAMENTO`, `PARALISADA`, `CONCLUIDA`.
* **`data_inicio`** (`models.DateField`): Data de início oficial.
* **`data_fim_prevista`** (`models.DateField`): Data estimada para entrega.

### 1.3. Modelo `Contrato` (`M2.1`)
* **`projeto`** (`models.ForeignKey('Projeto', on_delete=models.PROTECT)`).
* **`numero_contrato`** (`models.CharField`, max_length=50, unique=True): Identificador jurídico.
* **`valor_acordado`** (`models.DecimalField`, max_length=12, decimal_places=2): Valor inicial em contrato.
* **`valor_aditivos`** (`models.DecimalField`, max_length=12, decimal_places=2, default=0.00): Soma de aditivos financeiros contratados.
* **`vigencia_fim`** (`models.DateField`): Prazo final do contrato vigente.

### 1.4. Modelo `RelatorioDiarioObra` (RDO - `M2.2`)
* **`projeto`** (`models.ForeignKey('Projeto', on_delete=models.CASCADE)`).
* **`data_relatorio`** (`models.DateField`): O dia do registro de campo.
* **`clima_manha`** / **`clima_tarde`** (`models.CharField`): Choices: `ESTIAGEM`, `CHUVA_LEVE`, `CHUVA_FORTE`.
* **`condicao_trabalho`** (`models.CharField`): Choices: `PRATICAVEL`, `IMPRATICAVEL`.
* **`descricao_atividades`** (`models.TextField`): O que foi executado no dia.
* **`comentarios_mestre`** (`models.TextField`, blank=True): Observações gerais.
* **`usuario_registro`** (`models.ForeignKey('core.Usuario', on_delete=models.PROTECT)`): O apontador que gerou o relatório.

### 1.5. Modelo `FotoRDO`
* **`rdo`** (`models.ForeignKey('RelatorioDiarioObra', on_delete=models.CASCADE, related_name='fotos')`).
* **`arquivo_path`** (`models.CharField`, max_length=500): O caminho relativo/URL do arquivo armazenado na AWS S3. Nunca salve arquivos diretamente no banco ou em disco local em produção.

---

## 2. Regras de Negócio e Engenharia de S3 (`M2.2`)

Para manter a aplicação performática e segura, o upload de fotos do RDO seguirá o padrão de **Presigned URLs**.

1. **Ação Mobile:** O usuário do canteiro (`OPERACIONAL`) abre a tela do RDO no celular para subir uma foto.
2. **Requisição de Assinatura:** O Django gera uma URL temporária e autenticada da AWS S3 (via biblioteca `boto3`) e envia para a tela (via Alpine.js).
3. **Upload Direto:** O celular do usuário envia a foto diretamente para o bucket da AWS S3 utilizando essa URL.
4. **Persistência:** O Django apenas salva a string do caminho do arquivo no modelo `FotoRDO`. O servidor Django nunca processa o binário da imagem, economizando memória RAM e banda.

---

## 3. Diretrizes de Interface (UI) e UX do Módulo

O RDO é alimentado pelo pessoal de campo. Portanto, a tela de criação do RDO deve seguir um design **estritamente móvel e à prova de dedos sujos de cimento**:

* **Seleções Grandes:** Clima e Condições de Trabalho devem utilizar botões de seleção grandes e visuais (estilo cartões), em vez de dropdowns pequenos.
* **Inputs Textuais:** Campo de texto de atividades com suporte a quebras de linha fáceis.
* **Feedback de Upload:** O Alpine.js deve exibir uma barra de progresso visual enquanto as imagens sobem para o S3.

---

## 4. Otimização de Banco de Dados (Prevenção de N+1)

Toda listagem de RDOs ou Projetos no dashboard do engenheiro deve buscar os dados relacionados de uma só vez.
* *Query de exemplo obrigatória para a IA:*
  ```python
  # Evita disparar 1 query por cliente ao listar projetos
  projetos = Projeto.objects.select_related('cliente').all()
  
  # Evita disparar centenas de queries ao ler o feed de RDOs com fotos
  rdos = RelatorioDiarioObra.objects.select_related('projeto', 'usuario_registro').prefetch_related('fotos').all()
  ```
