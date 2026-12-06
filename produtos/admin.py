from django.contrib import admin
from .models import Produto, Pedido




# Register your models here.


admin.site.register(Produto)

@admin.register(Pedido)
class PedidoAdmin(admin.ModelAdmin):
    list_display = ('cliente', 'produto', 'quantidade', 'total', 'status', 'horario_retirada', 'data')
    list_editable = ('status',)