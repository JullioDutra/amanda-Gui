from django.db.models import Count
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, render
from django.templatetags.static import static
from django.views.decorators.http import require_POST

from .forms import FotoConvidadoForm, RSVPForm
from .models import (
    CHA_BAR,
    CELEBRACAO_CHOICES,
    Celebracao,
    Evento,
    FotoGaleria,
    Presente,
    Presenteador,
    celebracao_ativa,
)
from .pix import gerar_payload_pix, gerar_qrcode_base64

TIPOS_VALIDOS = {tipo for tipo, _ in CELEBRACAO_CHOICES}


def home(request):
    evento = Evento.objects.first()
    tipo = evento.celebracao_ativa if evento else CHA_BAR

    # Os noivos (logados) podem pré-visualizar a outra celebração com ?ver=
    previa = request.GET.get("ver")
    em_previa = bool(request.user.is_authenticated and previa in TIPOS_VALIDOS and previa != tipo)
    if em_previa:
        tipo = previa

    celebracao = Celebracao.objects.filter(tipo=tipo).prefetch_related("locais").first()
    presentes = (
        Presente.objects.da_celebracao(tipo)
        .filter(disponivel=True)
        .annotate(total_escolhido=Count("presenteadores"))
        .order_by("ordem", "titulo")
    )

    imagem_inspiracao = None
    if celebracao and celebracao.imagem_inspiracao:
        imagem_inspiracao = celebracao.imagem_inspiracao.url
    elif tipo == CHA_BAR:
        imagem_inspiracao = static("img/inspire-se.jpg")

    foto_casal = evento.foto_casal.url if evento and evento.foto_casal else static("img/casal.jpg")

    context = {
        "evento": evento,
        "celebracao": celebracao,
        "tipo": tipo,
        "eh_cha_bar": tipo == CHA_BAR,
        "em_previa": em_previa,
        "locais": celebracao.locais.all() if celebracao else [],
        "presentes": presentes,
        "imagem_inspiracao": imagem_inspiracao,
        "foto_casal": foto_casal,
        "fotos": FotoGaleria.objects.all().order_by("ordem"),
        "form": RSVPForm(),
        "foto_form": FotoConvidadoForm(),
    }
    return render(request, "convite/home.html", context)


@require_POST
def rsvp_submit(request):
    """
    Recebe o envio do formulário de RSVP via fetch/AJAX e responde em JSON.
    A confirmação fica registrada na celebração que o site está exibindo.
    """
    tipo = celebracao_ativa()
    celebracao = Celebracao.objects.filter(tipo=tipo).first()
    if celebracao and not celebracao.aceita_confirmacao:
        return JsonResponse(
            {"ok": False, "erro": "As confirmações estão encerradas."}, status=403
        )

    form = RSVPForm(request.POST)
    if form.is_valid():
        rsvp = form.save(commit=False)
        rsvp.celebracao = tipo
        rsvp.save()
        return JsonResponse({"ok": True})
    return JsonResponse({"ok": False, "errors": form.errors}, status=400)


@require_POST
def presente_pix(request, pk):
    """
    Registra o nome de quem está presenteando. Se o presente tiver chave PIX,
    gera na hora o QR Code PIX real (payload EMV/BR Code); se não tiver, é um
    presente físico e só fica registrado quem vai levar o item.
    """
    presente = get_object_or_404(
        Presente.objects.da_celebracao(celebracao_ativa()), pk=pk, disponivel=True
    )
    nome = request.POST.get("nome_presenteador", "").strip()
    if not nome:
        return JsonResponse(
            {"ok": False, "erro": "Informe seu nome para continuar."}, status=400
        )
    if presente.esgotado:
        return JsonResponse(
            {"ok": False, "erro": "Esse presente já foi escolhido por outra pessoa. Que tal outro da lista?"},
            status=409,
        )

    Presenteador.objects.create(presente=presente, nome=nome[:150])

    if not presente.usa_pix:
        return JsonResponse({"ok": True, "fisico": True, "titulo": presente.titulo})

    evento = Evento.objects.first()
    payload = gerar_payload_pix(
        chave=presente.chave_pix,
        nome_recebedor=evento.nome_recebedor_pix if evento else "NOIVOS",
        cidade=evento.cidade_pix if evento else "BRASIL",
        valor=presente.valor,
        descricao=presente.titulo,
    )

    return JsonResponse({
        "ok": True,
        "fisico": False,
        "titulo": presente.titulo,
        "chave_pix": presente.chave_pix,
        "qrcode_base64": gerar_qrcode_base64(payload),
    })


@require_POST
def foto_convidado_upload(request):
    """
    Recebe uma foto enviada por um convidado. Só aceita o envio se o
    campo `permitir_fotos_convidados` do Evento estiver ativado no admin.
    As fotos ficam pendentes de aprovação (campo `aprovada`) antes de
    aparecerem publicamente.
    """
    evento = Evento.objects.first()
    if not evento or not evento.permitir_fotos_convidados:
        return JsonResponse(
            {"ok": False, "erro": "O envio de fotos não está disponível no momento."},
            status=403,
        )

    form = FotoConvidadoForm(request.POST, request.FILES)
    if form.is_valid():
        form.save()
        return JsonResponse({"ok": True})
    return JsonResponse({"ok": False, "errors": form.errors}, status=400)
