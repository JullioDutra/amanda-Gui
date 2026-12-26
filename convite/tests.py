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


class EditarSitePeloPainelTests(TestCase):
    def setUp(self):
        self.client.force_login(get_user_model().objects.create(username="noivos"))
        self.url = reverse("painel:configuracoes")

    def test_pagina_abre(self):
        r = self.client.get(self.url)
        self.assertContains(r, "Editar Site")
        self.assertContains(r, 'value="Chá Bar"')

    def test_exige_login(self):
        self.client.logout()
        self.assertEqual(self.client.get(self.url).status_code, 302)

    def test_alterar_data_e_frases_do_cha_bar(self):
        r = self.client.post(self.url, {
            "secao": "celebracao",
            "celebracao-titulo": "Chá Bar da Amanda",
            "celebracao-chamada": "Bora celebrar!",
            "celebracao-data_hora": "2027-05-08T15:30",
            "celebracao-traje": "Esporte",
            "celebracao-mensagem_convite": "Venha!",
            "celebracao-texto_presentes": "",
            "celebracao-aceita_confirmacao": "on",
        })
        self.assertRedirects(r, self.url)
        c = Celebracao.objects.get(tipo="cha_bar")
        self.assertEqual(c.chamada, "Bora celebrar!")
        self.assertEqual(c.data_hora.astimezone().strftime("%d/%m/%Y"), "08/05/2027")
        self.assertContains(self.client.get("/"), "Bora celebrar!")

    def test_adicionar_e_excluir_local(self):
        def dados(**extra):
            base = {"secao": "locais", "locais-TOTAL_FORMS": "1", "locais-INITIAL_FORMS": "0",
                    "locais-MIN_NUM_FORMS": "0", "locais-MAX_NUM_FORMS": "1000",
                    "locais-0-titulo": "Local", "locais-0-descricao": "Espaço Flor",
                    "locais-0-endereco": "Rua A, 1", "locais-0-link_maps": "",
                    "locais-0-icone": "map-pin", "locais-0-ordem": "0"}
            base.update(extra)
            return base

        self.assertRedirects(self.client.post(self.url, dados()), self.url)
        local = Celebracao.objects.get(tipo="cha_bar").locais.get()
        self.assertContains(self.client.get("/"), "Espaço Flor")

        self.client.post(self.url, dados(**{"locais-INITIAL_FORMS": "1", "locais-0-id": str(local.pk),
                                            "locais-0-DELETE": "on"}))
        self.assertFalse(Celebracao.objects.get(tipo="cha_bar").locais.exists())

    def test_editar_casamento_pelo_seletor(self):
        self.client.post(reverse("painel:ver_celebracao"), {"celebracao": "casamento", "voltar": "configuracoes"})
        r = self.client.get(self.url)
        self.assertContains(r, 'value="Nosso Casamento"')

    def test_trocar_foto_do_casal(self):
        import io
        from django.core.files.uploadedfile import SimpleUploadedFile
        from PIL import Image
        buf = io.BytesIO()
        Image.new("RGB", (10, 10), "white").save(buf, "JPEG")
        foto = SimpleUploadedFile("nova.jpg", buf.getvalue(), content_type="image/jpeg")
        evento = Evento.objects.get()
        campos = {f"evento-{k}": v for k, v in {
            "nome_noiva": "Amanda", "nome_noivo": "Guilherme", "iniciais": "A&G",
            "versiculo_texto": evento.versiculo_texto, "versiculo_referencia": "Mt 19:6",
            "mensagem_final": "Obrigado", "nome_recebedor_pix": "NOIVOS", "cidade_pix": "BRASIL",
        }.items()}
        with self.settings(MEDIA_ROOT=__import__("tempfile").mkdtemp()):
            r = self.client.post(self.url, {"secao": "evento", "evento-foto_casal": foto, **campos})
            self.assertRedirects(r, self.url)
            evento.refresh_from_db()
            self.assertTrue(evento.foto_casal.name.startswith("casal/"))
            self.assertContains(self.client.get("/"), evento.foto_casal.url)


class FotosDosPresentesTests(TestCase):
    def test_sugestoes_tem_imagem_que_existe(self):
        from django.contrib.staticfiles import finders
        sugestoes = Presente.objects.filter(celebracao="cha_bar")
        self.assertEqual(sugestoes.count(), 16)
        for p in sugestoes:
            self.assertIsNotNone(finders.find(p.imagem_padrao), p.titulo)
        self.assertContains(self.client.get("/"), "img/presentes/cafeteira.jpg")

    def test_foto_enviada_pelo_painel_aparece_e_abre(self):
        import io
        import tempfile
        from django.core.files.uploadedfile import SimpleUploadedFile
        from PIL import Image

        self.client.force_login(get_user_model().objects.create(username="noivos"))
        presente = Presente.objects.get(titulo="Cafeteira")
        url = reverse("painel:foto_presente", args=[presente.pk])
        buf = io.BytesIO()
        Image.new("RGB", (10, 10), "white").save(buf, "JPEG")
        with tempfile.TemporaryDirectory() as pasta, self.settings(MEDIA_ROOT=pasta):
            self.client.post(url, {"imagem": SimpleUploadedFile("c.jpg", buf.getvalue())})
            presente.refresh_from_db()
            self.assertTrue(presente.imagem)
            self.assertContains(self.client.get("/"), presente.imagem.url)

            self.client.post(url, {"imagem": SimpleUploadedFile("c.jpg", b"nao e imagem")})
            nome = presente.imagem.name
            presente.refresh_from_db()
            self.assertEqual(presente.imagem.name, nome)

    def test_rota_media_existe_sem_debug(self):
        from django.urls import resolve
        self.assertEqual(resolve("/media/presentes/a.jpg").kwargs["path"], "presentes/a.jpg")
