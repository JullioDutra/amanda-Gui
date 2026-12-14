from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from painel.models import ConvidadoLista

from .models import Celebracao, Evento, Presente, Presenteador, RSVP


class ChaBarECasamentoTests(TestCase):
    """O site começa no Chá Bar (dados iniciais) e os noivos trocam para o Casamento."""

    def setUp(self):
        self.evento = Evento.objects.get()
        Celebracao.objects.get(tipo="cha_bar").locais.create(titulo="Local", descricao="Salão do Chá")
        Celebracao.objects.get(tipo="casamento").locais.create(titulo="Cerimônia", descricao="Igreja Matriz")

    def entrar(self):
        self.client.force_login(get_user_model().objects.create(username="noivos"))

    def test_site_comeca_no_cha_bar(self):
        r = self.client.get("/")
        self.assertContains(r, "Amanda")
        self.assertContains(r, "Guilherme")
        self.assertContains(r, "Salão do Chá")
        self.assertNotContains(r, "Igreja Matriz")
        self.assertContains(r, "inspire-se.jpg")
        self.assertContains(r, "melhor SIM")

    def test_rsvp_fica_na_celebracao_ativa(self):
        self.client.post(reverse("convite:rsvp_submit"),
                         {"nome_completo": "Ana", "telefone": "1", "quantidade_convidados": 1})
        self.assertEqual(RSVP.objects.get().celebracao, "cha_bar")

    def test_noivos_trocam_para_o_casamento_pelo_painel(self):
        self.entrar()
        self.client.post(reverse("painel:publicar_celebracao"), {"celebracao": "casamento"})
        self.evento.refresh_from_db()
        self.assertEqual(self.evento.celebracao_ativa, "casamento")

        r = self.client.get("/")
        self.assertContains(r, "Igreja Matriz")
        self.assertNotContains(r, "Salão do Chá")

        self.client.post(reverse("convite:rsvp_submit"),
                         {"nome_completo": "Bia", "telefone": "2", "quantidade_convidados": 2})
        self.assertEqual(RSVP.objects.get(nome_completo="Bia").celebracao, "casamento")

    def test_valor_invalido_nao_troca(self):
        self.entrar()
        self.client.post(reverse("painel:publicar_celebracao"), {"celebracao": "outra"})
        self.evento.refresh_from_db()
        self.assertEqual(self.evento.celebracao_ativa, "cha_bar")

    def test_troca_exige_login(self):
        r = self.client.post(reverse("painel:publicar_celebracao"), {"celebracao": "casamento"})
        self.assertEqual(r.status_code, 302)
        self.evento.refresh_from_db()
        self.assertEqual(self.evento.celebracao_ativa, "cha_bar")

    def test_previa_so_para_noivos(self):
        self.assertNotContains(self.client.get("/?ver=casamento"), "Igreja Matriz")
        self.entrar()
        r = self.client.get("/?ver=casamento")
        self.assertContains(r, "Igreja Matriz")
        self.assertContains(r, "Pré-visualização")

    def test_painel_separa_as_listas(self):
        ConvidadoLista.objects.create(nome="Prima do Chá", celebracao="cha_bar")
        ConvidadoLista.objects.create(nome="Tio do Casamento", celebracao="casamento")
        self.entrar()

        r = self.client.get(reverse("painel:dashboard"))
        self.assertEqual([l["nome"] for l in r.context["lista_json"]], ["Prima do Chá"])

        self.client.post(reverse("painel:ver_celebracao"), {"celebracao": "casamento"})
        r = self.client.get(reverse("painel:dashboard"))
        self.assertEqual([l["nome"] for l in r.context["lista_json"]], ["Tio do Casamento"])
        # Ver os dados de outra celebração não muda o site
        self.evento.refresh_from_db()
        self.assertEqual(self.evento.celebracao_ativa, "cha_bar")

        # Convidado novo entra na lista que está sendo vista no painel
        self.client.post(reverse("painel:lista_adicionar"), {"nome": "Avó"}, content_type="application/json")
        self.assertEqual(ConvidadoLista.objects.get(nome="Avó").celebracao, "casamento")


class PresentesTests(TestCase):
    def test_sugestoes_do_cha_bar_criadas(self):
        self.assertTrue(Presente.objects.filter(celebracao="cha_bar", titulo="Cafeteira").exists())

    def test_presente_fisico_registra_nome_e_esgota(self):
        presente = Presente.objects.get(titulo="Cafeteira")  # limite 1, sem PIX
        url = reverse("convite:presente_pix", args=[presente.pk])

        r = self.client.post(url, {"nome_presenteador": "Carla"}).json()
        self.assertEqual(r, {"ok": True, "fisico": True, "titulo": "Cafeteira"})
        self.assertEqual(Presenteador.objects.get().nome, "Carla")
        self.assertContains(self.client.get("/"), "Já escolhido")

        self.assertEqual(self.client.post(url, {"nome_presenteador": "Duda"}).status_code, 409)

    def test_presente_pix_gera_qr(self):
        presente = Presente.objects.create(celebracao="ambos", titulo="Lua de mel", chave_pix="a@b.com", valor=100)
        r = self.client.post(reverse("convite:presente_pix", args=[presente.pk]), {"nome_presenteador": "Edu"}).json()
        self.assertTrue(r["ok"])
        self.assertFalse(r["fisico"])
        self.assertTrue(r["qrcode_base64"])

    def test_presente_de_outra_celebracao_nao_aparece(self):
        presente = Presente.objects.create(celebracao="casamento", titulo="Viagem", chave_pix="x")
        self.assertNotContains(self.client.get("/"), "Viagem")
        r = self.client.post(reverse("convite:presente_pix", args=[presente.pk]), {"nome_presenteador": "F"})
        self.assertEqual(r.status_code, 404)
