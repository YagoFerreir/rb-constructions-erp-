from django.db import models
from apps.core.validators import cnpj_validator  # Importando o validador


class Cliente(models.Model):
    """
    Representa o cliente contratante das obras.
    """
    razao_social = models.CharField('Razão Social', max_length=200)
    cnpj = models.CharField('CNPJ', max_length=18, unique=True, validators=[cnpj_validator])
    contato_nome = models.CharField('Nome do Contrato', max_length=100, blank=True)

    class Meta:
        verbose_name = 'Cliente'
        verbose_name_plural = 'Clientes'
    
    def __str__(self):
        return f"{self.razao_social} ({self.cnpj})"


class Projeto(models.Model):
    """
    Representa o canteiro de obras (Projeto físico).
    """
    # Opções engessadas de status da obra
    STATUS_CHOICES = [
        ('PLANEJAMENTO', 'Planejamento'),
        ('EM_ANDAMENTO', 'Em Andamento'),
        ('PARALISADA', 'Paralisada'),
        ('CONCLUIDA', 'Concluída'),
    ]

    cliente = models.ForeignKey(Cliente, on_delete=models.PROTECT, verbose_name='Cliente')
    nome = models.CharField('Nome da Obra', max_length=150)
    endereco = models.CharField('Endereço Completo', max_length=255)
    status = models.CharField('Status da Obra', max_length=20, choices=STATUS_CHOICES, default='PLANEJAMENTO')
    data_inicio = models.DateField('Data de Início')
    data_fim_prevista = models.DateField('Data de Entrega Prevista')

    class Meta:
        verbose_name = 'Projeto / Obra'
        verbose_name_plural = 'Projetos / Obras'
    
    def __str__(self):
        return f"{self.nome} ({self.cliente.razao_social})"
