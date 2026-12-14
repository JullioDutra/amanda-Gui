"""
Dados iniciais: o Evento de Amanda & Guilherme, as duas celebrações
(Chá Bar e Casamento) e a lista de sugestões do Chá Bar baseada na imagem
"Inspire-se". Tudo pode ser editado ou apagado depois no admin/painel.

As datas e horários do Chá Bar são provisórios — ajuste em
Admin → Celebrações.
"""
from datetime import datetime
from zoneinfo import ZoneInfo

from django.db import migrations

TZ = ZoneInfo("America/Sao_Paulo")

TEXTO_PRESENTES = (
    "Gostaríamos de dizer que estamos muito felizes em compartilhar esse momento "
    "com vocês, está cada vez mais perto do melhor SIM que poderíamos dar ✨\n\n"
    "Aqui está uma lista de presentes como sugestão, caso queiram e possam nos "
    "presentear, desde já ficamos muito felizes por todo apoio e agradecemos de "
    "coração 🤍"
)

# (título, ícone, descrição) — itens da imagem "Inspire-se"
SUGESTOES_CHA_BAR = [
    ("Liquidificador", "blend", "Preto ou inox"),
    ("Cafeteira", "coffee", "Preta"),
    ("Jogo de panelas", "cooking-pot", "Preto"),
    ("Chaleira", "flame", "Branca com detalhe em bambu"),
    ("Faqueiro", "utensils", "Inox com cabo preto"),
    ("Jogo de copos", "glass-water", "Vidro transparente"),
    ("Jogo de pratos", "circle", "Brancos"),
    ("Lixeira", "trash-2", "Inox com pedal"),
    ("Ferro de passar", "shirt", "Preto"),
    ("Kit de utensílios de cozinha", "chef-hat", "Silicone preto com cabo de bambu"),
    ("Potes de vidro para mantimentos", "package", "Vidro com tampa de bambu"),
    ("Jogo de cama", "bed-double", "Cinza"),
    ("Jogo de xícaras", "coffee", "Pretas"),
    ("Jogo de toalhas", "bath", "Preto ou cinza"),
    ("Moedor de sal e pimenta", "salad", "Madeira"),
    ("Potes herméticos", "box", "Vidro com tampa de bambu"),
]


def criar(apps, schema_editor):
    Evento = apps.get_model("convite", "Evento")
    Celebracao = apps.get_model("convite", "Celebracao")
    Presente = apps.get_model("convite", "Presente")

    if not Evento.objects.exists():
        Evento.objects.create(
            nome_noiva="Amanda",
            nome_noivo="Guilherme",
            iniciais="A&G",
            celebracao_ativa="cha_bar",
        )

    if not Celebracao.objects.filter(tipo="cha_bar").exists():
        Celebracao.objects.create(
            tipo="cha_bar",
            titulo="Chá Bar",
            chamada="Antes do grande dia, uma festa para começar a celebrar...",
            data_hora=datetime(2027, 4, 17, 16, 0, tzinfo=TZ),  # provisório
            traje="Esporte",
            mensagem_convite=(
                "Queremos você com a gente no nosso Chá Bar! Vai ser uma tarde "
                "de muita alegria, comidinhas, drinks e risadas, celebrando o "
                "começo do nosso lar."
            ),
            texto_presentes=TEXTO_PRESENTES,
        )

    if not Celebracao.objects.filter(tipo="casamento").exists():
        Celebracao.objects.create(
            tipo="casamento",
            titulo="Nosso Casamento",
            chamada="Com a bênção de Deus e de nossas famílias...",
            data_hora=datetime(2027, 7, 17, 16, 0, tzinfo=TZ),  # confirme o horário
            traje="Esporte Fino",
            mensagem_convite=(
                "Temos a alegria de convidar você para celebrar conosco o dia em "
                "que uniremos nossas vidas diante do altar do Senhor, recebendo o "
                "Sacramento do Matrimônio."
            ),
            texto_presentes=TEXTO_PRESENTES,
        )

    if not Presente.objects.exists():
        Presente.objects.bulk_create([
            Presente(
                celebracao="cha_bar", titulo=titulo, icone=icone, descricao=descricao,
                limite=1, ordem=i,
            )
            for i, (titulo, icone, descricao) in enumerate(SUGESTOES_CHA_BAR, start=1)
        ])


class Migration(migrations.Migration):
    dependencies = [("convite", "0001_initial")]

    operations = [migrations.RunPython(criar, migrations.RunPython.noop)]
