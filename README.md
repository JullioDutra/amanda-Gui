# Amanda & Guilherme — Chá Bar e Casamento (Django)

Site do convite de Amanda & Guilherme, com o Chá Bar e o Casamento. Data,
locais, presentes, chave PIX e fotos são editáveis pelo **admin do Django**
e pelo **Painel dos Noivos**, sem precisar mexer em código.

## Chá Bar e Casamento

O site tem **duas celebrações**, cada uma com data, horário, traje, textos,
locais, lista de presentes, lista de convidados e confirmações próprias:

1. **Chá Bar**, que acontece primeiro. É o que o site mostra quando começa.
2. **Casamento**, que fica no ar depois do Chá Bar.

**Para trocar o que o site mostra:** no **Painel dos Noivos** (`/painel/`),
use o bloco "O site está mostrando" e clique em **Casamento** (ou em
**Chá Bar** para voltar). Também dá para trocar em Admin → Evento →
"Celebração exibida no site".

No mesmo bloco, em **"Dados deste painel"**, vocês escolhem de qual
celebração querem ver convidados, confirmações e presentes. Isso **não**
muda o site. Logados, também dá para pré-visualizar a outra celebração em
`/?ver=casamento` ou `/?ver=cha_bar`.

**Tudo se edita pelo painel:** clique em **Editar Site** (`/painel/site/`).
Lá dá para escolher Chá Bar ou Casamento e mudar:
- data, horário, traje, título e frases do início do site;
- texto da lista de presentes e imagem de inspiração;
- locais (nome, endereço, link do Google Maps), com opção de adicionar e excluir;
- nomes, monograma, foto do casal, versículo, mensagem final e dados do PIX.

O `/admin/` continua funcionando, mas não é mais necessário no dia a dia.

> As datas vêm pré-preenchidas: Casamento em 17/07/2027 às 16h e Chá Bar
> em 17/04/2027 às 16h. **A data do Chá Bar e os dois horários são
> provisórios.** Ajustem em Editar Site.

## O que é editável

| Model           | O que controla                                                          |
|------------------|--------------------------------------------------------------------------|
| `Evento`         | Nomes dos noivos, monograma, foto do casal, celebração exibida no site, versículo, mensagem final, dados do PIX e o toggle de fotos dos convidados |
| `Celebracao`     | Chá Bar / Casamento: título, frase de abertura, data/hora, traje, texto do convite, texto da lista de presentes, imagem de inspiração e se aceita confirmações |
| `Local`          | Locais de cada celebração (nome, endereço, ícone, link do Maps)          |
| `Presente`       | Cards da lista. Campo **Lista** = Chá Bar, Casamento ou ambos. Com **chave PIX** gera QR Code; **sem chave PIX** é presente físico (o convidado só avisa que vai levar). **Quantidade desejada** marca o item como "Já escolhido" quando atingida |
| `Presenteador`   | Quem escolheu cada presente (nome + data)                               |
| `FotoGaleria`    | Fotos da galeria                                                        |
| `FotoConvidado`  | Fotos enviadas pelos convidados (aguardam aprovação)                    |
| `RSVP`           | Confirmações de presença, separadas por celebração                       |

Os dados iniciais (migração `convite/0002_dados_iniciais`) já criam o
Evento, as duas celebrações e uma lista de sugestões do Chá Bar baseada na
imagem "Inspire-se": liquidificador, cafeteira, jogo de panelas etc., como
presentes físicos de 1 unidade cada. Editem ou apaguem à vontade.

## Tema

Cores da logo A & G: azul `#46789A` (botões e títulos), celeste `#8EC3E3`
(detalhes), gelo `#CDE8F7` e fundo `#F5FAFD`. As imagens ficam em
`static/img/`: `logo.png` (fundo transparente), `casal.jpg` e
`inspire-se.jpg`. A foto do casal pode ser trocada em Admin → Evento.

## QR Code PIX automático

Cada presente gera, na hora, um QR Code PIX real (payload EMV/BR Code, o
mesmo padrão "Copia e Cola" usado por qualquer app de banco) — não é mais
um desenho estático. Antes de mostrar o QR Code, o convidado precisa
informar o nome de quem está presenteando; esse nome fica registrado no
admin, dentro da própria página de cada Presente.

Para o QR Code funcionar corretamente, preencha em **Evento → Dados para o
PIX**:
- **Nome do recebedor**: até 25 caracteres, aparece no app de quem for pagar.
- **Cidade**: até 15 caracteres, sem acento é mais seguro (ex: `ANAPOLIS`).

## Fotos enviadas pelos convidados

Em **Evento**, marque **"Permitir que convidados enviem fotos da
cerimônia"** para exibir o botão de upload na seção da cerimônia do site.
Desmarcado, o botão simplesmente não aparece. As fotos enviadas chegam em
**FotoConvidado** no admin, com o campo `aprovada` desmarcado por padrão —
é uma etapa de moderação antes de decidir se elas vão para a galeria
pública (adicione-as manualmente em `FotoGaleria` se aprovar).

## Painel dos Noivos (acesso restrito)

Em `/painel/` fica uma tela completa, separada do site público, só para os
noivos controlarem a lista de convidados. **Não existe cadastro público** —
o acesso é feito com login e senha criados por vocês via
`python manage.py createsuperuser` (ou qualquer usuário criado no
`/admin/`). Sem login, `/painel/` redireciona direto para a tela de entrada.

O que o painel mostra:
- **Cards com estatísticas**: quantos estão na lista, quantos confirmaram,
  quantos ainda faltam, % de confirmação, total de pessoas esperadas e
  quantas pessoas já confirmaram pelo formulário do site.
- **Importar planilha**: suba um `.xlsx` ou `.csv` com colunas `Nome`
  (obrigatória), `Telefone`, `Quantidade` e `Grupo` — nessa ordem ou não,
  o sistema identifica pelo nome da coluna. Tem um botão para baixar um
  modelo de planilha pronto. Nomes repetidos são ignorados automaticamente.
- **Adicionar convidado manualmente**, sem precisar de planilha.
- **Lista de convidados** com status "Confirmado" (calculado automaticamente
  ao bater o nome com algum RSVP recebido pelo site, ou marcado manualmente
  pelos noivos) ou "Falta confirmar", com filtro por status, busca por nome,
  botão para alternar o status na marra e excluir.
- **Tabela separada com todas as confirmações recebidas pelo site**, mesmo
  que a pessoa ainda não esteja na planilha importada.

Link discreto para o painel no rodapé do site ("Painel dos Noivos"); como
o acesso exige login, convidados comuns não conseguem entrar mesmo vendo o link.

## Como rodar localmente

```bash
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt

python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

Depois acesse:
- `http://127.0.0.1:8000/` → site do convite
- `http://127.0.0.1:8000/admin/` → painel para cadastrar o Evento, Locais, Presentes e Fotos

## Primeiro acesso

O `migrate` já cria o Evento e as duas celebrações. Depois, é só entrar em
`/painel/` → **Editar Site** e cadastrar a data e os locais de cada uma.

## Próximos passos sugeridos

- Antes de publicar, definir as variáveis de ambiente `DJANGO_SECRET_KEY`,
  `DJANGO_DEBUG=False` e `DJANGO_ALLOWED_HOSTS` (ex: `amandaeguilherme.pythonanywhere.com`)
- Configurar um banco Postgres em produção (hoje está em SQLite)
- Adicionar proteção anti-spam no formulário de RSVP (ex: honeypot ou captcha)
