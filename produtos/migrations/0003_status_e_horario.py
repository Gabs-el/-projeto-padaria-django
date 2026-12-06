from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('produtos', '0002_pedido_total'),
    ]

    operations = [
        migrations.AddField(
            model_name='pedido',
            name='horario_retirada',
            field=models.CharField(blank=True, default='', max_length=5),
        ),
        migrations.AlterField(
            model_name='pedido',
            name='status',
            field=models.CharField(
                choices=[
                    ('pendente', 'Pendente'),
                    ('preparo', 'Em preparo'),
                    ('pronto', 'Pronto para retirada'),
                    ('entregue', 'Entregue'),
                ],
                default='pendente',
                max_length=10,
            ),
        ),
    ]