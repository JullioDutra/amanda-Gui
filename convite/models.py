from django.core.exceptions import ValidationError
from django.db import models
from django.templatetags.static import static

CHA_BAR = "cha_bar"
CASAMENTO = "casamento"
CELEBRACAO_CHOICES = [
    (CHA_BAR, "Chá Bar"),
    (CASAMENTO, "Casamento"),
]
AMBOS = "ambos"
PRESENTE_CELEBRACAO_CHOICES = CELEBRACAO_CHOICES + [(AMBOS, "Chá Bar e Casamento")]


def celebracao_ativa():
    """Qual celebração o site está mostrando agora (definida pelos noivos)."""
    evento = Evento.objects.only("celebracao_ativa").first()
    return evento.celebracao_ativa if evento else CASAMENTO


class Evento(models.Model):
    """
    Dados gerais dos noivos. Pensado como singleton: deve existir apenas um
    registro (ver admin.py, que bloqueia criação de um segundo).

    O campo `celebracao_ativa` decide qual celebração o site mostra: primeiro
    o Chá Bar e, depois dele, o Casamento. Cada uma tem a própria data,
    locais, presentes e confirmações (ver `Celebracao`).
    """
    nome_noivo = models.CharField("Nome do noivo", max_length=100, default="Guilherme")
    nome_noiva = models.CharField("Nome da noiva", max_length=100, default="Amanda")
    iniciais = models.CharField("Iniciais (monograma)", max_length=5, default="A&G")

    celebracao_ativa = models.CharField(
        "Celebração exibida no site", max_length=20, choices=CELEBRACAO_CHOICES,
        default=CHA_BAR,
        help_text="Troque para 'Casamento' depois do Chá Bar. Também dá para "
                  "alternar direto pelo Painel dos Noivos.",
    )

    versiculo_texto = models.TextField(
        "Texto do versículo",
        default="Assim, eles já não são dois, mas sim uma só carne. "
                "Portanto, o que Deus uniu ninguém separe.",
    )
    versiculo_referencia = models.CharField(
        "Referência do versículo", max_length=50, default="Mateus 19:6"
    )

    mensagem_final = models.TextField(
        "Mensagem final dos noivos",
        default="Mais do que celebrar um casamento, queremos celebrar a fidelidade de "
                "Deus em nossas vidas. A presença de cada pessoa torna este momento "
                "ainda mais especial. Obrigado por fazer parte da nossa história.",
    )

    foto_casal = models.ImageField(
        "Foto do casal", upload_to="casal/", blank=True, null=True,
        help_text="Aparece logo abaixo da abertura do site. Em branco, usa a foto padrão.",
    )

    nome_recebedor_pix = models.CharField(
        "Nome do recebedor (para o PIX)", max_length=25, default="NOIVOS",
        help_text="Máximo 25 caracteres. É o nome que aparece no app do banco de quem for pagar.",
    )
    cidade_pix = models.CharField(
        "Cidade (para o PIX)", max_length=15, default="BRASIL",
        help_text="Máximo 15 caracteres. Prefira sem acentos, ex: ANAPOLIS.",
    )

    permitir_fotos_convidados = models.BooleanField(
        "Permitir que convidados enviem fotos", default=False,
        help_text="Quando ativado, exibe um botão na galeria para os convidados "
                  "subirem suas próprias fotos do evento.",
    )

    def clean(self):
        if not self.pk and Evento.objects.exists():
            raise ValidationError(
                "Já existe um evento cadastrado. Edite o registro existente "
                "em vez de criar um novo."
            )

    def save(self, *args, **kwargs):
        self.full_clean()
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.nome_noiva} & {self.nome_noivo}"

    @property
    def celebracao(self):
        """A `Celebracao` que o site está exibindo agora (ou None)."""
        return Celebracao.objects.filter(tipo=self.celebracao_ativa).first()

    class Meta:
        verbose_name = "Evento"
        verbose_name_plural = "Evento"


class Celebracao(models.Model):
    """
    Uma das duas festas: o Chá Bar (primeiro) ou o Casamento. Cada uma tem
    data, horário, traje, textos e locais próprios.
    """
    tipo = models.CharField("Celebração", max_length=20, choices=CELEBRACAO_CHOICES, unique=True)
    titulo = models.CharField(
        "Título", max_length=100,
        help_text="Aparece no topo do site. Ex: 'Chá Bar' ou 'Nosso Casamento'.",
    )
    chamada = models.CharField(
        "Frase de abertura", max_length=150, blank=True,
        help_text="Frase curta acima do texto do convite.",
    )
    data_hora = models.DateTimeField("Data e hora")
    traje = models.CharField("Traje", max_length=100, blank=True)
    mensagem_convite = models.TextField("Texto do convite")
    texto_presentes = models.TextField(
        "Texto da lista de presentes", blank=True,
        help_text="Aparece logo acima da lista de presentes desta celebração.",
    )
    imagem_inspiracao = models.ImageField(
        "Imagem de inspiração (cores e estilo dos presentes)",
        upload_to="inspiracao/", blank=True, null=True,
        help_text="Opcional. No Chá Bar, se ficar em branco, usa a imagem 'Inspire-se' padrão.",
    )
    aceita_confirmacao = models.BooleanField(
        "Receber confirmações de presença pelo site", default=True,
    )

    class Meta:
        ordering = ["data_hora"]
        verbose_name = "Celebração"
        verbose_name_plural = "Celebrações (Chá Bar e Casamento)"

    def __str__(self):
        return f"{self.get_tipo_display()} — {self.data_hora:%d/%m/%Y}"


class Local(models.Model):
    SUBTIPO_LOCAL_CHOICES = [
        ("", "—"),
        ("cerimonia", "Cerimônia"),
        ("recepcao", "Recepção"),
    ]

    celebracao = models.ForeignKey(
        Celebracao, on_delete=models.CASCADE, related_name="locais",
        verbose_name="Celebração",
    )
    subtipo_local = models.CharField(
        "Subtipo", max_length=20, choices=SUBTIPO_LOCAL_CHOICES, blank=True, default="",
        help_text="Use quando houver mais de um endereço (ex: cerimônia e recepção).",
    )
    icone = models.CharField(
        "Ícone (nome do lucide-icons)", max_length=50, default="map-pin",
        help_text="Nome de um ícone válido em lucide.dev (ex: map-pin, church, wine, party-popper)",
    )
    titulo = models.CharField("Título do card", max_length=100, help_text="Ex: Cerimônia, Recepção, Local")
    descricao = models.CharField("Nome do lugar", max_length=200, help_text="Ex: Paróquia São José Operário")
    endereco = models.CharField("Endereço", max_length=250, blank=True)
    link_maps = models.URLField("Link do Google Maps", blank=True)
    ordem = models.PositiveIntegerField("Ordem", default=0)

    class Meta:
        ordering = ["ordem"]
        verbose_name = "Local"
        verbose_name_plural = "Locais"

    def __str__(self):
        return f"{self.titulo}: {self.descricao}"


class PresenteQuerySet(models.QuerySet):
    def da_celebracao(self, tipo):
        return self.filter(celebracao__in=[tipo, AMBOS])


class Presente(models.Model):
    celebracao = models.CharField(
        "Lista", max_length=20, choices=PRESENTE_CELEBRACAO_CHOICES, default=celebracao_ativa,
        help_text="Em qual lista o presente aparece.",
    )
    titulo = models.CharField("Título", max_length=100)
    descricao = models.TextField("Descrição", blank=True)
    valor = models.DecimalField(
        "Valor (R$)", max_digits=10, decimal_places=2, null=True, blank=True,
        help_text="Deixe em branco para exibir 'Valor Livre' (ou nada, se não tiver PIX).",
    )
    icone = models.CharField(
        "Ícone (lucide-icons)", max_length=50, default="gift",
        help_text="Ex: utensils-crossed, coffee, cooking-pot, wine, bed-double, plane",
    )
    imagem = models.ImageField("Foto do presente", upload_to="presentes/", blank=True, null=True)
    imagem_padrao = models.CharField(
        max_length=100, blank=True, default="", editable=False,
        help_text="Imagem de static/ usada enquanto não houver foto enviada.",
    )
    chave_pix = models.CharField(
        "Chave PIX", max_length=140, blank=True,
        help_text="Em branco = presente físico: o convidado só informa o nome e "
                  "avisa que vai levar o item (comum no Chá Bar).",
    )
    limite = models.PositiveSmallIntegerField(
        "Quantidade desejada", null=True, blank=True,
        help_text="Quantas pessoas podem escolher esse presente. Ao atingir, o "
                  "card aparece como 'Já escolhido'. Em branco = sem limite.",
    )
    disponivel = models.BooleanField("Disponível para presentear", default=True)
    ordem = models.PositiveIntegerField("Ordem de exibição", default=0)

    objects = PresenteQuerySet.as_manager()

    class Meta:
        ordering = ["ordem", "titulo"]
        verbose_name = "Presente"
        verbose_name_plural = "Lista de presentes"

    def __str__(self):
        return self.titulo

    @property
    def imagem_url(self):
        """Foto enviada pelos noivos ou, sem ela, a imagem padrão (se houver)."""
        if self.imagem:
            return self.imagem.url
        return static(self.imagem_padrao) if self.imagem_padrao else ""

    @property
    def usa_pix(self):
        return bool(self.chave_pix)

    @property
    def esgotado(self):
        if self.limite is None:
            return False
        return self.presenteadores.count() >= self.limite

    @property
    def valor_exibicao(self):
        if self.valor is None:
            return "Valor Livre" if self.usa_pix else ""
        return f"R$ {self.valor:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")


class Presenteador(models.Model):
    """Registro de quem escolheu presentear cada item (nome informado no site)."""
    presente = models.ForeignKey(Presente, on_delete=models.CASCADE, related_name="presenteadores")
    nome = models.CharField("Nome de quem presenteou", max_length=150)
    criado_em = models.DateTimeField("Registrado em", auto_now_add=True)

    class Meta:
        ordering = ["-criado_em"]
        verbose_name = "Registro de presente"
        verbose_name_plural = "Registros de quem presenteou"

    def __str__(self):
        return f"{self.nome} → {self.presente.titulo}"


class FotoGaleria(models.Model):
    imagem = models.ImageField("Foto", upload_to="galeria/")
    legenda = models.CharField("Legenda", max_length=100, blank=True)
    ordem = models.PositiveIntegerField("Ordem", default=0)

    class Meta:
        ordering = ["ordem"]
        verbose_name = "Foto da galeria"
        verbose_name_plural = "Fotos da galeria"

    def __str__(self):
        return self.legenda or f"Foto {self.pk}"


class FotoConvidado(models.Model):
    """Fotos enviadas pelos próprios convidados (visível na área do admin para moderação)."""
    nome_convidado = models.CharField("Nome do convidado", max_length=150, blank=True)
    imagem = models.ImageField("Foto", upload_to="fotos_convidados/")
    criado_em = models.DateTimeField("Enviada em", auto_now_add=True)
    aprovada = models.BooleanField(
        "Aprovada para exibir na galeria pública", default=False,
        help_text="Marque para essa foto passar a aparecer na galeria do site.",
    )

    class Meta:
        ordering = ["-criado_em"]
        verbose_name = "Foto enviada por convidado"
        verbose_name_plural = "Fotos enviadas por convidados"

    def __str__(self):
        return self.nome_convidado or f"Foto convidado {self.pk}"


class RSVP(models.Model):
    celebracao = models.CharField(
        "Celebração", max_length=20, choices=CELEBRACAO_CHOICES, default=celebracao_ativa,
    )
    nome_completo = models.CharField("Nome completo", max_length=150)
    telefone = models.CharField("Telefone", max_length=30)
    quantidade_convidados = models.PositiveSmallIntegerField("Quantidade de convidados", default=1)
    mensagem = models.TextField("Mensagem para os noivos", blank=True)
    criado_em = models.DateTimeField("Enviado em", auto_now_add=True)

    class Meta:
        ordering = ["-criado_em"]
        verbose_name = "Confirmação de presença"
        verbose_name_plural = "Confirmações de presença (RSVP)"

    def __str__(self):
        return f"{self.nome_completo} ({self.quantidade_convidados} pessoa(s))"
