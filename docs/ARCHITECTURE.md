# Engenharia de Software - Diretrizes Arquiteturais (RB Gestão)

Este documento define os padrões técnicos, restrições e boas práticas obrigatórias para o desenvolvimento do ERP RB Gestão. Toda inteligência artificial ou desenvolvedor atuando neste projeto deve seguir estas regras estritamente.

## 1. Paradigma e Padrões de Projeto
* **Server-Side Rendering (SSR):** O projeto utiliza Django Templates renderizados no servidor. Não utilize frameworks SPA (React, Vue) nem APIs REST isoladas, a menos que explicitamente solicitado.
* **Fat Models, Skinny Views:** A lógica de negócios, cálculos de valores (como o snapshot de diárias e CCU) e validações devem residir nos Models (ou em Services dedicados dentro de cada App), mantendo as Views limpas.
* **Separação por Apps:** O projeto é estritamente modularizado. Não cruze importações de modelos diretamente de forma circular. Use chaves estrangeiras baseadas em strings (ex: `models.ForeignKey('obras.Projeto', ...)`).

## 2. Padrões de Código e Backend (Python/Django)
* **Python 3.12+ Nativo:** Utilize recursos modernos como *Type Hinting* (tipagem de dados) em todas as funções e métodos.
* **Prevenção de Queries N+1:** Ao realizar consultas que envolvam relacionamentos (`ForeignKey`, `OneToOne`, `ManyToMany`), utilize obrigatoriamente `select_related()` ou `prefetch_related()`. Queries em loops geram reprovação imediata no Code Review.
* **Segurança de Dados:** Consultas ao banco de dados que envolvam o contexto de uma obra ou empresa devem sempre ser filtradas pelo ID do contexto logado para evitar vazamento de dados (*IDOR vulnerability*).

## 3. Padrões de Interface (Tailwind CSS + Alpine.js)
* **Utility-First:** Toda a estilização deve ser feita via classes nativas do Tailwind CSS diretamente nos templates Django. Não crie arquivos CSS customizados extensos.
* **Reatividade Leve:** Para modais, abas, carregamentos assíncronos simples e validações em tempo real na tela, utilize atributos do Alpine.js (`x-data`, `x-show`, `x-on`).
* **Responsividade:** Telas operacionais (como o Relatório Diário de Obra - RDO) devem ser prioritariamente focadas em dispositivos móveis (*Mobile-First*), prevendo o uso em canteiros de obras.

## 4. Banco de Dados (PostgreSQL)
* **Precisão Decimal:** Para valores monetários, taxas, custos unitários e diárias, utilize estritamente `models.DecimalField` com `max_digits=12` e `decimal_places=2` (ou mais se o cálculo de insumos exigir). Nunca utilize `FloatField`.
* **Tratamento de Exclusão (on_delete):** Nunca utilize `models.CASCADE` em registros financeiros ou de auditoria cruciais (como contratos ou apontamentos realizados). Prefira `models.PROTECT` ou implementação de Soft Delete (`is_active=False`).
