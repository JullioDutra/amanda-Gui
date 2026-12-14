from django.contrib import admin

from .models import (
    Celebracao,
    Evento,
    FotoConvidado,
    FotoGaleria,
    Local,
    Presente,
    Presenteador,
    RSVP,
)


@admin.register(Evento)
class EventoAdmin(admin.ModelAdmin):
    fieldsets = (
        ("Qual celebração o site mostra agora", {
            "fields": ("celebracao_ativa",),
            "description": "Primeiro o Chá Bar; depois dele, troque para Casamento.",
        }),
        ("Noivos", {
            "fields": ("nome_noiva", "nome_noivo", "iniciais", "foto_casal"),
        }),
        ("Versículo", {
            "fields": ("versiculo_texto", "versiculo_referencia"),
        }),
        ("Mensagem final", {
            "fields": ("mensagem_final",),
        }),
        ("Dados para o PIX (QR Code)", {
            "fields": ("nome_recebedor_pix", "cidade_pix"),
            "description": "Usados para montar o QR Code PIX de cada presente.",
        }),
        ("Fotos enviadas por convidados", {
            "fields": ("permitir_fotos_convidados",),
        }),
    )

    def has_add_permission(self, request):
        # Só permite criar o Evento se ainda não existir nenhum (singleton)
        return not Evento.objects.exists()


class LocalInline(admin.StackedInline):
    model = Local
    extra = 1
    fields = (("titulo", "subtipo_local", "icone", "ordem"), "descricao", "endereco", "link_maps")


@admin.register(Celebracao)
class CelebracaoAdmin(admin.ModelAdmin):
    list_display = ("tipo", "titulo", "data_hora", "traje", "aceita_confirmacao")
    inlines = [LocalInline]
    fieldsets = (
        (None, {"fields": ("tipo", "titulo", "data_hora", "traje", "aceita_confirmacao")}),
        ("Textos", {"fields": ("chamada", "mensagem_convite", "texto_presentes", "imagem_inspiracao")}),
    )


@admin.register(Local)
class LocalAdmin(admin.ModelAdmin):
    list_display = ("titulo", "descricao", "celebracao", "subtipo_local", "ordem")
    list_editable = ("ordem",)
    list_filter = ("celebracao", "subtipo_local")
    ordering = ("celebracao", "ordem")


class PresenteadorInline(admin.TabularInline):
    model = Presenteador
    extra = 0
    fields = ("nome", "criado_em")
    readonly_fields = ("nome", "criado_em")
    can_delete = True
    verbose_name_plural = "Quem já escolheu este presente (registrado automaticamente)"

    def has_add_permission(self, request, obj=None):
        return False


@admin.register(Presente)
class PresenteAdmin(admin.ModelAdmin):
    list_display = ("titulo", "celebracao", "valor", "chave_pix", "limite", "disponivel", "ordem", "total_presenteadores")
    list_editable = ("disponivel", "ordem")
    list_filter = ("celebracao", "disponivel")
    search_fields = ("titulo", "chave_pix")
    ordering = ("ordem",)
    inlines = [PresenteadorInline]

    @admin.display(description="Escolhido por")
    def total_presenteadores(self, obj):
        return obj.presenteadores.count()


@admin.register(Presenteador)
class PresenteadorAdmin(admin.ModelAdmin):
    list_display = ("nome", "presente", "criado_em")
    list_filter = ("presente__celebracao", "presente")
    search_fields = ("nome",)
    readonly_fields = ("presente", "nome", "criado_em")

    def has_add_permission(self, request):
        return False


@admin.register(FotoGaleria)
class FotoGaleriaAdmin(admin.ModelAdmin):
    list_display = ("legenda", "ordem")
    list_editable = ("ordem",)
    ordering = ("ordem",)


@admin.register(FotoConvidado)
class FotoConvidadoAdmin(admin.ModelAdmin):
    list_display = ("nome_convidado", "criado_em", "aprovada")
    list_editable = ("aprovada",)
    list_filter = ("aprovada",)
    search_fields = ("nome_convidado",)


@admin.register(RSVP)
class RSVPAdmin(admin.ModelAdmin):
    list_display = ("nome_completo", "celebracao", "telefone", "quantidade_convidados", "criado_em")
    readonly_fields = ("criado_em",)
    search_fields = ("nome_completo", "telefone")
    list_filter = ("celebracao", "criado_em")
