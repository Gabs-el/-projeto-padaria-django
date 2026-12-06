from django.core.validators import MinValueValidator
from django.db import models

# Create your models here.
class Produto(models.Model):
    nome = models.CharField(max_length=100)
    descricao = models.TextField(blank=True)
    preco = models.DecimalField(max_digits=5, decimal_places=2)
    disponivel = models.BooleanField(default=False)

    def __str__(self):
        return self.nome


class Pedido(models.Model):
    cliente = models.CharField(max_length=100)
    telefone = models.CharField(max_length=15)
    produto = models.ForeignKey(Produto, on_delete=models.PROTECT)
    quantidade = models.PositiveSmallIntegerField(validators=[MinValueValidator(1)])
    data = models.DateTimeField(auto_now_add=True)

    STATUS_PENDENTE = 'pendente'
    STATUS_PREPARO = 'preparo'
    STATUS_PRONTO = 'pronto'
    STATUS_ENTREGUE = 'entregue'

    STATUS_CHOICES = [
        (STATUS_PENDENTE, 'Pendente'),
        (STATUS_PREPARO, 'Em preparo'),
        (STATUS_PRONTO, 'Pronto para retirada'),
        (STATUS_ENTREGUE, 'Entregue'),
    ]

    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default=STATUS_PENDENTE)
    horario_retirada = models.CharField(max_length=5, blank=True, default='')

    total = models.DecimalField(
        max_digits=8,
        decimal_places=2,
        null=True,
        blank=True
    )