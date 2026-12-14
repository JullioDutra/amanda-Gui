import unicodedata

SESSAO_CELEBRACAO = "painel_celebracao"


def normalizar_nome(nome: str) -> str:
    """
    Remove acentos, caixa e espaços extras para comparar nomes de forma
    tolerante (ex: 'José da Silva ' e 'jose da silva' são considerados iguais).
    """
    nome = nome or ""
    nome = unicodedata.normalize("NFKD", nome).encode("ASCII", "ignore").decode("ASCII")
    return " ".join(nome.lower().split())


def celebracao_do_painel(request):
    """
    Celebração cujos dados (convidados, confirmações, presentes) o painel está
    mostrando. Por padrão é a mesma que o site exibe; os noivos podem trocar
    a visualização sem mexer no site.
    """
    from convite.models import CELEBRACAO_CHOICES, celebracao_ativa

    tipo = request.session.get(SESSAO_CELEBRACAO)
    if tipo in dict(CELEBRACAO_CHOICES):
        return tipo
    return celebracao_ativa()
