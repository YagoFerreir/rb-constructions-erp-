from django.contrib.auth.base_user import BaseUserManager


class CustomUserManager(BaseUserManager):
    """
    Gerenciador customizado onde o e-mail é o identificador único para autenticação, em vez do nome de usário (username).
    """
    def create_user(self, email, password=None, **extra_fields):
        """
        Cria e salva um usuário com o email e senha fornecidos.
        """
        if not email:
            raise ValueError('O endereço de e-mail é obrigatório.')

        # Normaliza o e-mail (converte o domínio para minúsculas: ex@TEST.com -> ex@test.com)
        email = self.normalize_email(email)    


        # Define valores padrão para segurança e controle

        extra_fields.setdefault('is_active', True)   
        extra_fields.setdefault('is_staff', False)   
        extra_fields.setdefault('is_superuser', False)
        extra_fields.setdefault('role', 'OPERACIONAL') # Acesso minimo por padrão

        # Cria o objeto usuário na memória, define a senha encriptada e salva no banco
        user = self.model(email=email, **extra_fields)
        user.set_password(password) # Faz o hashing seguro da senha 
        user.save(using=self._db)  # Opcional, mas boa prática
        return user

    def create_superuser(self, email, password=None, **extra_fields):
        """
        Cria e salva um superusuário com o email e senha fornecidos.
        """
        extra_fields.setdefault('is_staff', True)           # Acesso ao painel administrativo do Django
        extra_fields.setdefault('is_superuser', True)       # Necessário para acessar o Admin Site do Django
        extra_fields.setdefault('is_active', True)
        extra_fields.setdefault('role', 'OWNER')            # Super usuário é sempre o dono do sistema

        if extra_fields.get('is_staff') is not True:
            raise ValueError('Superusuário deve ter is_staff=True.')
        if extra_fields.get('is_superuser') is not True:
            raise ValueError('Superusuário deve ter is_superuser=True.')

        # Chama o método create_user que já definimos para criar o usuário
        return self.create_user(email, password, **extra_fields)

