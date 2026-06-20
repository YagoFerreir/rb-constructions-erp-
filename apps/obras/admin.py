from django.contrib import admin
from apps.obras.models import Cliente, Projeto


@admin.register(Cliente)
class ClienteAdmin(admin.ModelAdmin):
    # Exibe colunas organizadas na listagem de clientes no admin.
    list_display = ('razao_social', 'cnpj', 'contato_nome')
    # Barra de busca no admin
    search_fields = ('razao_social', 'cnpj')


@admin.register(Projeto)
class ProjetoAdmin(admin.ModelAdmin):
    # Exibe colunas importantes sobre o status das obras no admin.
    list_display = ('nome', 'cliente', 'status', 'data_inicio', 'data_fim_prevista')
    # Permite filtrar as obras por cliente ou status na barra lateral.
    list_filter = ('status', 'cliente')
    search_fields = ('nome', 'cliente__razao_social')
    ordering = ('-data_inicio',)
