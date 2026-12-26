from django.db import migrations

IMAGENS = {
    "Liquidificador": "liquidificador",
    "Cafeteira": "cafeteira",
    "Jogo de panelas": "panelas",
    "Chaleira": "chaleira",
    "Faqueiro": "faqueiro",
    "Jogo de copos": "copos",
    "Jogo de pratos": "pratos",
    "Lixeira": "lixeira",
    "Ferro de passar": "ferro",
    "Kit de utensílios de cozinha": "utensilios",
    "Potes de vidro para mantimentos": "mantimentos",
    "Jogo de cama": "cama",
    "Jogo de xícaras": "xicaras",
    "Jogo de toalhas": "toalhas",
    "Moedor de sal e pimenta": "moedor",
    "Potes herméticos": "hermeticos",
}


def preencher(apps, schema_editor):
    Presente = apps.get_model("convite", "Presente")
    for titulo, arquivo in IMAGENS.items():
        Presente.objects.filter(titulo=titulo, imagem_padrao="").update(
            imagem_padrao=f"img/presentes/{arquivo}.jpg"
        )


class Migration(migrations.Migration):
    dependencies = [("convite", "0003_presente_imagem_padrao")]
    operations = [migrations.RunPython(preencher, migrations.RunPython.noop)]
