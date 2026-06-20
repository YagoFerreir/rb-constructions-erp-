from django.core.validators import RegexValidator

# Criamos um validador baseado em Expressão Regular (Regex)
# Ele exige que o CNPJ siga estritamente o padrão brasileiro: XX.XXX.XXX/XXXX-XX
cnpj_validator = RegexValidator(
    regex=r'^\d{2}\.\d{3}\.\d{3}/\d{4}-\d{2}$',
    message="O CNPJ deve estar no formato XX.XXX.XXX/XXXX-XX.",
    code='invalid_cnpj'
)