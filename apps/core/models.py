from django.contrib.auth.models import AbstractUser
from django.db import models
from apps.core.managers import CustomUserManager 

class Usuario(AbstractUser):
    """
    Modelo de Usuário customizado para a plataforma ERP RB Gestão.
    Substitui o login tradicional por e-mail e implementa o controle RBAC
    """

    # Níveis de Acesso engessados de acordo com ARCHITECTURE.models
    ROLE_CHOICES = [
        ('OWNER', 'Dono da Empresa'),
        ('ADMIN', 'Administrador / Engenheiro'),
        ('OPERACIONAL', 'Apontador / Mestre de Obra'),
    ]
    # Removemos o campo username herdado do AbstractUser para evitar duplicidade
    username = None

    # Configuração dos novos campos físicos no banco de dados
    email = models.EmailField('Endereço de E-mail', unique=True)
    nome_completo = models.CharField('Nome Completo', max_length=150)
    telefone = models.CharField('Telefone', max_length=20, blank=True, null=True)
    role = models.CharField(
        'Nível de Acesso (Role)',
        max_length=20,
        choices=ROLE_CHOICES,
        default='OPERACIONAL'
    )

    # Diz ao Django que o campo de login agora é o e-mail
    USERNAME_FIELD = 'email'

    # Define quais campos adicionais são obrigatórios ao rodar 'createsuperuser'
    REQUIRED_FIELDS = ['nome_completo']

    # Aponta para o gerenciador customizado de criação de usuários
    objects = CustomUserManager()
    
    class Meta:
        verbose_name = 'Usuário'
        verbose_name_plural = 'Usuários'
    
    def __str__(self):
        return f"{self.nome_completo} ({self.email}) - {self.get_role_display()}"