from django.db.models import Model
from django.shortcuts import render, redirect
from .models import Produto,Pedido
# Create your views here.


HORARIOS_DISPONIVEIS = [
    f'{h:02d}:{m:02d}'
    for h in range(8, 19)
    for m in (0, 15, 30, 45)
    if not (h == 18 and m > 0)
]


def catalogo(request):
    produtos = Produto.objects.filter(disponivel=True)

    return render(request, 'produtos/catalogo.html', {'produtos': produtos})


from django.shortcuts import render, get_object_or_404
from .models import Produto, Pedido



def fazer_pedido(request):
    produtos = Produto.objects.filter(disponivel=True)

    if request.method == 'POST':
        cliente = request.POST.get('cliente', '').strip()
        telefone = request.POST.get('telefone', '').strip()
        produto_id = request.POST.get('produto')
        horario_retirada = request.POST.get('horario_retirada', '').strip()

        try:
            quantidade = int(request.POST.get('quantidade'))
        except (TypeError, ValueError):
            quantidade = 0

        if (not cliente or not telefone or quantidade < 1
                or horario_retirada not in HORARIOS_DISPONIVEIS):
            return render(request, 'produtos/pedido.html', {
                'produtos': produtos,
                'horarios': HORARIOS_DISPONIVEIS,
                'erro': 'Preencha todos os campos corretamente.',
            })

        produto = get_object_or_404(Produto, id=produto_id, disponivel=True)
        total = produto.preco * quantidade

        pedido = Pedido.objects.create(
            cliente=cliente,
            telefone=telefone,
            produto=produto,
            quantidade=quantidade,
            total=total,
            horario_retirada=horario_retirada,
        )

        return redirect('confirmacao', pedido_id=pedido.id)

    return render(request, 'produtos/pedido.html', {
        'produtos': produtos,
        'horarios': HORARIOS_DISPONIVEIS,
    })


def confirmacao_pedido(request, pedido_id):
    pedido = get_object_or_404(Pedido, id=pedido_id)

    return render(request, 'produtos/confirmacao.html', {
        'pedido': pedido
    })





