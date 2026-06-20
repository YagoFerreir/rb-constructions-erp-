from django.core.validators import RegexValidator

# O validador agora exige estritamente 14 números limpos no banco
cnpj_validator = RegexValidator(
    regex=r'^\d{14}$',
    message="O CNPJ interno deve conter exatamente 14 dígitos numéricos.",
    code='invalid_cnpj'
)