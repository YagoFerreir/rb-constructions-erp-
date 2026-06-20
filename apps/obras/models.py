import re
from django.db import models
from apps.core.validators import cnpj_validator


class Cliente(models.Model):
    """
    Representa o cliente contratante das obras.
    """
    razao_social = models.CharField('Razão Social', max_length=200)
    # max_length=18 permite a entrada de máscaras na validação do formulário,
    # mas o clean() limpa para 14 caracteres antes do salvamento e da validação final.
    cnpj = models.CharField('CNPJ', max_length=18, unique=True, validators=[cnpj_validator])
    contato_nome = models.CharField('Nome do Contrato', max_length=100, blank=True, null=True)

    class Meta:
        verbose_name = 'Cliente'
        verbose_name_plural = 'Clientes'

    def clean(self):
        """Limpa o CNPJ removendo formatação antes de rodar os validadores do Django."""
        if self.cnpj:
            # Remove pontos, barras e traços vindos do formulário
            self.cnpj = re.sub(r'\D', '', self.cnpj)
        super().clean()

    def save(self, *args, **kwargs):
        """Força a execução do método clean antes de salvar no banco de dados."""
        self.full_clean()
        super().save(*args, **kwargs)

    @property
    def cnpj_formatado(self):
        """Exibe o CNPJ formatado nas telas do sistema (Jinja/Templates)."""
        if self.cnpj and len(self.cnpj) == 14:
            return f"{self.cnpj[:2]}.{self.cnpj[2:5]}.{self.cnpj[5:8]}/{self.cnpj[8:12]}-{self.cnpj[12:]}"
        return self.cnpj

    def __str__(self):
        return f"{self.razao_social} ({self.cnpj_formatado})"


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
