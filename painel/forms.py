from django import forms
from .models import ConvidadoLista
from convite.models import Presente



class UploadPlanilhaForm(forms.Form):
    arquivo = forms.FileField(
        label="Planilha (.xlsx ou .csv)",
        help_text="Colunas aceitas: nome, telefone, quantidade_esperada, grupo, confirmado, observacoes.",
        widget=forms.FileInput(attrs={
            "accept": ".xlsx,.csv",
            "class": "block w-full text-xs text-stone-600 file:mr-3 file:py-2 file:px-4 file:rounded-lg file:border-0 file:text-xs file:font-medium file:bg-[#46789A] file:text-white hover:file:bg-[#3A6584] cursor-pointer",
        }),
    )


class PresenteForm(forms.ModelForm):
    # Definimos initial=True para o checkbox já vir marcado como Ativo ao abrir o painel
    disponivel = forms.BooleanField(
        label="Ativo no site (Disponível para presentear)",
        required=False,
        initial=True,
        widget=forms.CheckboxInput(attrs={
            "class": "w-4 h-4 rounded text-[#46789A] focus:ring-[#46789A] border-stone-300 cursor-pointer"
        }),
    )

    class Meta:
        model = Presente
        fields = ["celebracao", "titulo", "valor", "icone", "chave_pix", "limite", "imagem", "ordem", "disponivel"]
        widgets = {
            "celebracao": forms.Select(attrs={
                "class": "border border-stone-200 rounded-lg px-3 py-2 text-sm w-full focus:border-[#46789A] outline-none",
            }),
            "limite": forms.NumberInput(attrs={
                "placeholder": "Qtd. desejada (vazio = sem limite)",
                "min": "1",
                "class": "border border-stone-200 rounded-lg px-3 py-2 text-sm w-full focus:border-[#46789A] outline-none",
            }),
            "titulo": forms.TextInput(attrs={
                "placeholder": "Título (ex: Jantar Romântico)",
                "class": "border border-stone-200 rounded-lg px-3 py-2 text-sm w-full focus:border-[#46789A] outline-none",
            }),
            "valor": forms.NumberInput(attrs={
                "placeholder": "Valor R$ (vazio = Valor Livre)",
                "step": "0.01",
                "class": "border border-stone-200 rounded-lg px-3 py-2 text-sm w-full focus:border-[#46789A] outline-none",
            }),
            "icone": forms.TextInput(attrs={
                "placeholder": "Ícone (ex: gift, plane, utensils-crossed)",
                "class": "border border-stone-200 rounded-lg px-3 py-2 text-sm w-full focus:border-[#46789A] outline-none",
            }),
            "chave_pix": forms.TextInput(attrs={
                "placeholder": "Chave PIX (vazio = presente físico)",
                "class": "border border-stone-200 rounded-lg px-3 py-2 text-sm w-full focus:border-[#46789A] outline-none",
            }),
            "ordem": forms.NumberInput(attrs={
                "placeholder": "Sequência (ex: 1, 2, 3...)",
                "min": "0",
                "class": "border border-stone-200 rounded-lg px-3 py-2 text-sm w-full focus:border-[#46789A] outline-none",
                "title": "Ordem em que o presente aparece no site (menor aparece primeiro)",
            }),
            "imagem": forms.FileInput(attrs={
                "accept": "image/jpeg,image/png,image/webp",
                "class": "block w-full text-xs text-stone-600 file:mr-3 file:py-1.5 file:px-3 file:rounded-lg file:border-0 file:text-xs file:bg-stone-200 file:text-stone-700 hover:file:bg-stone-300 cursor-pointer",
            }),
        }


class FotoPresenteForm(forms.Form):
    imagem = forms.ImageField()


class ConvidadoManualForm(forms.ModelForm):
    class Meta:
        model = ConvidadoLista
        fields = ["nome", "telefone", "quantidade_esperada", "grupo", "observacoes"]
        widgets = {
            "nome": forms.TextInput(attrs={"placeholder": "Nome completo"}),
            "telefone": forms.TextInput(attrs={"placeholder": "(00) 00000-0000"}),
            "grupo": forms.TextInput(attrs={"placeholder": "Ex: Família da noiva"}),
            "observacoes": forms.TextInput(attrs={"placeholder": "Opcional"}),
        }


# --- Edição do site pelo painel (sem precisar do /admin/) ---

from django.forms import inlineformset_factory  # noqa: E402

from convite.models import Celebracao, Evento, Local  # noqa: E402

CAMPO = "border border-stone-200 rounded-lg px-3 py-2 text-sm w-full focus:border-[#46789A] outline-none bg-white"
ARQUIVO = ("block w-full text-xs text-stone-600 file:mr-3 file:py-1.5 file:px-3 file:rounded-lg "
           "file:border-0 file:text-xs file:bg-stone-200 file:text-stone-700 hover:file:bg-stone-300 cursor-pointer")


def _estilizar(form):
    for campo in form.fields.values():
        w = campo.widget
        if isinstance(w, forms.CheckboxInput):
            w.attrs.setdefault("class", "w-4 h-4 rounded border-stone-300 cursor-pointer")
        elif isinstance(w, forms.ClearableFileInput):
            w.attrs.setdefault("class", ARQUIVO)
            w.attrs.setdefault("accept", "image/*")
        else:
            w.attrs.setdefault("class", CAMPO)


class EventoForm(forms.ModelForm):
    class Meta:
        model = Evento
        fields = [
            "nome_noiva", "nome_noivo", "iniciais", "foto_casal",
            "versiculo_texto", "versiculo_referencia", "mensagem_final",
            "nome_recebedor_pix", "cidade_pix", "permitir_fotos_convidados",
        ]
        widgets = {
            "versiculo_texto": forms.Textarea(attrs={"rows": 3}),
            "mensagem_final": forms.Textarea(attrs={"rows": 4}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        _estilizar(self)


class CelebracaoForm(forms.ModelForm):
    data_hora = forms.DateTimeField(
        label="Data e hora",
        input_formats=["%Y-%m-%dT%H:%M"],
        widget=forms.DateTimeInput(attrs={"type": "datetime-local"}, format="%Y-%m-%dT%H:%M"),
    )

    class Meta:
        model = Celebracao
        fields = [
            "titulo", "chamada", "data_hora", "traje", "mensagem_convite",
            "texto_presentes", "imagem_inspiracao", "aceita_confirmacao",
        ]
        widgets = {
            "mensagem_convite": forms.Textarea(attrs={"rows": 4}),
            "texto_presentes": forms.Textarea(attrs={"rows": 5}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        _estilizar(self)


class LocalForm(forms.ModelForm):
    class Meta:
        model = Local
        fields = ["titulo", "descricao", "endereco", "link_maps", "icone", "ordem"]
        labels = {"descricao": "Nome do lugar"}
        widgets = {
            "titulo": forms.TextInput(attrs={"placeholder": "Ex: Cerimônia, Recepção, Local"}),
            "descricao": forms.TextInput(attrs={"placeholder": "Ex: Espaço Jardim"}),
            "endereco": forms.TextInput(attrs={"placeholder": "Rua, número, bairro, cidade"}),
            "link_maps": forms.URLInput(attrs={"placeholder": "https://maps.app.goo.gl/..."}),
            "icone": forms.TextInput(attrs={"placeholder": "map-pin"}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        _estilizar(self)


LocalFormSet = inlineformset_factory(
    Celebracao, Local, form=LocalForm, extra=1, can_delete=True,
)
