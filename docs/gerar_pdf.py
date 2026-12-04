"""
Gera o PDF de documentação do trabalho (UML + Padrões de Projeto).

Uso:  python3 gerar_pdf.py [URL_DO_REPOSITORIO] [CAMINHO_DE_SAIDA.pdf]
"""
import os
import sys
import zlib
from xml.sax.saxutils import escape

from PIL import Image as PILImage
from pygments import lex
from pygments.lexers import JavaLexer
from pygments.token import Token
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY, TA_LEFT
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import cm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (BaseDocTemplate, CondPageBreak, Frame, Image, KeepTogether,
                                NextPageTemplate, PageBreak, PageTemplate, Paragraph, Spacer,
                                Table, TableStyle, XPreformatted)
from reportlab.platypus.tableofcontents import TableOfContents

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DIAG = os.path.join(HERE, "diagrams")
SRC = os.path.join(ROOT, "src", "main", "java", "br", "unicatolica", "notificacoes")

REPO_URL = sys.argv[1] if len(sys.argv) > 1 else "https://github.com/SEU-USUARIO/sistema-notificacoes"
OUT = sys.argv[2] if len(sys.argv) > 2 else os.path.join(HERE, "Documentacao-Padroes-de-Projeto.pdf")
FULL_DIAGRAM = "/tmp/diagrama-classes-hd.png"
if not os.path.exists(FULL_DIAGRAM):
    FULL_DIAGRAM = os.path.join(DIAG, "diagrama-classes.png")

AUTHOR = "Robertt Ritchelly dos Santos Oliveira"
TITLE = "Sistema de Notificação Multicanal"

# ------------------------------------------------------------------ fontes
FD = "/usr/share/fonts/truetype/dejavu/"
for name, f in [("DV", "DejaVuSans.ttf"), ("DV-B", "DejaVuSans-Bold.ttf"), ("DV-I", "DejaVuSans-Oblique.ttf"),
                ("DV-BI", "DejaVuSans-BoldOblique.ttf"), ("DVM", "DejaVuSansMono.ttf"),
                ("DVM-B", "DejaVuSansMono-Bold.ttf"), ("DVM-I", "DejaVuSansMono-Oblique.ttf"),
                ("DVM-BI", "DejaVuSansMono-BoldOblique.ttf")]:
    pdfmetrics.registerFont(TTFont(name, FD + f))
pdfmetrics.registerFontFamily("DV", normal="DV", bold="DV-B", italic="DV-I", boldItalic="DV-BI")
pdfmetrics.registerFontFamily("DVM", normal="DVM", bold="DVM-B", italic="DVM-I", boldItalic="DVM-BI")

PRIMARY = colors.HexColor("#0D47A1")
ACCENT = colors.HexColor("#1976D2")
LIGHT = colors.HexColor("#F3F6FB")
GRID = colors.HexColor("#C5CEDB")
TEXT = colors.HexColor("#1F2933")

# ------------------------------------------------------------------ estilos
def S(name, **kw):
    base = dict(fontName="DV", fontSize=10, leading=15, textColor=TEXT, alignment=TA_LEFT)
    base.update(kw)
    return ParagraphStyle(name, **base)

B = S("B", spaceAfter=7)
BL = S("BL", leftIndent=16, bulletIndent=4, spaceAfter=3, alignment=TA_LEFT)
H1 = S("H1", fontName="DV-B", fontSize=17, leading=22, textColor=PRIMARY, spaceBefore=4, spaceAfter=10,
       alignment=TA_LEFT, keepWithNext=1)
H2 = S("H2", fontName="DV-B", fontSize=12.5, leading=17, textColor=ACCENT, spaceBefore=12, spaceAfter=6,
       alignment=TA_LEFT, keepWithNext=1)
H3 = S("H3", fontName="DV-B", fontSize=10.5, leading=14, textColor=TEXT, spaceBefore=8, spaceAfter=4,
       alignment=TA_LEFT, keepWithNext=1)
CAP = S("CAP", fontName="DV-I", fontSize=8.6, leading=12, textColor=colors.HexColor("#52606D"),
        alignment=TA_CENTER, spaceBefore=4, spaceAfter=10)
CAPL = S("CAPL", fontName="DV-I", fontSize=8.6, leading=12, textColor=colors.HexColor("#52606D"),
         alignment=TA_LEFT, spaceBefore=3, spaceAfter=10)
TC = S("TC", fontSize=8.8, leading=12, alignment=TA_LEFT)
TH = S("TH", fontName="DV-B", fontSize=8.8, leading=12, textColor=colors.white, alignment=TA_LEFT)
CODE = ParagraphStyle("CODE", fontName="DVM", fontSize=7.1, leading=9.5, textColor=TEXT,
                      backColor=colors.HexColor("#F6F8FA"), borderColor=colors.HexColor("#D0D7DE"),
                      borderWidth=0.6, borderPadding=6, leftIndent=8, rightIndent=8, spaceBefore=8,
                      spaceAfter=8)
TOC1 = S("TOC1", fontName="DV-B", fontSize=10.5, leading=17, alignment=TA_LEFT)
TOC2 = S("TOC2", fontSize=9.5, leading=14, leftIndent=16, alignment=TA_LEFT)

# ------------------------------------------------------------------ helpers
def P(t, st=B):
    return Paragraph(t, st)


def ul(items):
    return [Paragraph(t, BL, bulletText="•") for t in items]


def ol(items):
    return [Paragraph(t, BL, bulletText=f"{i}.") for i, t in enumerate(items, 1)]


def tbl(rows, widths, head=True):
    data = []
    for i, r in enumerate(rows):
        data.append([Paragraph(c, TH if (head and i == 0) else TC) if isinstance(c, str) else c for c in r])
    t = Table(data, colWidths=widths, repeatRows=1 if head else 0)
    style = [("GRID", (0, 0), (-1, -1), 0.5, GRID), ("VALIGN", (0, 0), (-1, -1), "TOP"),
             ("LEFTPADDING", (0, 0), (-1, -1), 5), ("RIGHTPADDING", (0, 0), (-1, -1), 5),
             ("TOPPADDING", (0, 0), (-1, -1), 4), ("BOTTOMPADDING", (0, 0), (-1, -1), 4)]
    if head:
        style += [("BACKGROUND", (0, 0), (-1, 0), PRIMARY),
                  ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, LIGHT])]
    t.setStyle(TableStyle(style))
    return [t, Spacer(1, 8)]


def note(text, bg="#E8F1FC", bar="#1976D2"):
    t = Table([[Paragraph(text, S("NOTE", fontSize=9.3, leading=13.5, alignment=TA_LEFT))]], colWidths=[17 * cm])
    t.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, -1), colors.HexColor(bg)),
                           ("LINEBEFORE", (0, 0), (0, -1), 3, colors.HexColor(bar)),
                           ("LEFTPADDING", (0, 0), (-1, -1), 10), ("RIGHTPADDING", (0, 0), (-1, -1), 8),
                           ("TOPPADDING", (0, 0), (-1, -1), 6), ("BOTTOMPADDING", (0, 0), (-1, -1), 6)]))
    return [t, Spacer(1, 8)]


def fit_image(path, max_w, max_h):
    w, h = PILImage.open(path).size
    k = min(max_w / w, max_h / h)
    return Image(path, width=w * k, height=h * k)


def figure(path, caption, max_w, max_h):
    return [KeepTogether([fit_image(path, max_w, max_h), Paragraph(caption, CAP)])]


# --- realce de sintaxe Java (Pygments -> markup do ReportLab)
COLORS = {Token.Keyword: "#0033B3", Token.Literal.String: "#067D17", Token.Comment: "#6A737D",
          Token.Literal.Number: "#1750EB", Token.Name.Decorator: "#9E880D", Token.Name.Class: "#00627A"}


def _color(tt):
    while tt is not None:
        if tt in COLORS:
            return COLORS[tt], tt in (Token.Comment,) or str(tt).startswith("Token.Comment")
        tt = tt.parent
    return None, False


def highlight(code):
    out = []
    for tt, val in lex(code, JavaLexer()):
        col, ital = _color(tt)
        parts = val.split("\n")
        for i, part in enumerate(parts):
            if part:
                e = escape(part)
                if col:
                    e = f'<font color="{col}">{e}</font>'
                if ital:
                    e = f"<i>{e}</i>"
                out.append(e)
            if i < len(parts) - 1:
                out.append("\n")
    return "".join(out).rstrip("\n")


def read_java(rel, start=None, end=None, strip_imports=True):
    """Lê um arquivo-fonte real do projeto (garante que o PDF reflete o código do repositório)."""
    with open(os.path.join(SRC, rel), encoding="utf-8") as f:
        lines = f.read().splitlines()
    if strip_imports:
        lines = [l for l in lines if not l.startswith(("package ", "import "))]
        while lines and not lines[0].strip():
            lines.pop(0)
    if start:
        i = next(k for k, l in enumerate(lines) if start in l)
        j = next(k for k in range(i, len(lines)) if end in lines[k]) if end else len(lines) - 1
        lines = lines[i:j + 1]
    return "\n".join(lines)


def code(text, caption):
    for l in text.splitlines():
        assert len(l) <= 112, f"linha longa demais ({len(l)}): {l}"
    return [KeepTogether([XPreformatted(highlight(text), CODE), Paragraph(caption, CAPL)])]


# ------------------------------------------------------------------ documento
class Doc(BaseDocTemplate):
    def __init__(self, *a, **k):
        super().__init__(*a, **k)
        self._seq = 0

    def afterFlowable(self, f):
        if isinstance(f, Paragraph) and f.style.name in ("H1", "H2"):
            lvl = 0 if f.style.name == "H1" else 1
            text = f.getPlainText()
            key = "sec%d" % zlib.crc32(text.encode("utf-8"))
            self.canv.bookmarkPage(key)
            self.canv.addOutlineEntry(text, key, level=lvl, closed=False)
            self.notify("TOCEntry", (lvl, text, self.page, key))


def on_cover(c, d):
    w, h = A4
    c.saveState()
    c.setFillColor(PRIMARY)
    c.rect(0, h - 11.5 * cm, w, 11.5 * cm, stroke=0, fill=1)
    c.setFillColor(ACCENT)
    c.rect(0, h - 11.5 * cm, w, 0.35 * cm, stroke=0, fill=1)
    c.setFillColor(colors.white)
    c.setFont("DV", 9.5)
    c.drawString(2.2 * cm, h - 2.4 * cm, "UNICATÓLICA  ·  QUIXADÁ - CE")
    c.setFont("DV", 10.5)
    c.drawString(2.2 * cm, h - 4.4 * cm, "TRABALHO INDIVIDUAL  ·  AULAS 9 A 15")
    c.setFont("DV-B", 29)
    c.drawString(2.2 * cm, h - 6.5 * cm, "Sistema de Notificação")
    c.drawString(2.2 * cm, h - 8.0 * cm, "Multicanal")
    c.setFont("DV", 12.5)
    c.drawString(2.2 * cm, h - 9.9 * cm, "UML avançada e Padrões de Projeto:")
    c.drawString(2.2 * cm, h - 10.6 * cm - 0.2 * cm, "Factory Method · Adapter · Observer")
    c.restoreState()


def on_page(c, d):
    w, h = c._pagesize
    c.saveState()
    c.setStrokeColor(GRID)
    c.setLineWidth(0.6)
    c.line(2 * cm, 1.55 * cm, w - 2 * cm, 1.55 * cm)
    c.setFont("DV", 7.8)
    c.setFillColor(colors.HexColor("#52606D"))
    c.drawString(2 * cm, 1.1 * cm, f"{TITLE}  ·  {AUTHOR}")
    c.drawRightString(w - 2 * cm, 1.1 * cm, f"Página {d.page}")
    c.restoreState()


def build():
    pw, ph = A4
    lw, lh = landscape(A4)
    doc = Doc(OUT, pagesize=A4, title=f"{TITLE}: Documentação do Projeto", author=AUTHOR,
              subject="UML avançada e Padrões de Projeto", leftMargin=2 * cm, rightMargin=2 * cm,
              topMargin=2 * cm, bottomMargin=2.2 * cm)
    doc.addPageTemplates([
        PageTemplate("cover", [Frame(2.2 * cm, 2 * cm, pw - 4.4 * cm, ph - 13.5 * cm, id="c")], onPage=on_cover),
        PageTemplate("portrait", [Frame(2 * cm, 2.2 * cm, pw - 4 * cm, ph - 4.2 * cm, id="p")], onPage=on_page),
        PageTemplate("landscape", [Frame(1.6 * cm, 2.1 * cm, lw - 3.2 * cm, lh - 3.6 * cm, id="l")],
                     onPage=on_page, pagesize=landscape(A4)),
    ])
    s = []
    W = 17 * cm

    # ================================================================= CAPA
    s += [Spacer(1, 1.2 * cm)]
    info = [["Aluno", AUTHOR], ["Matrícula", "2024010299"], ["Curso", "Sistema de Informação"],
            ["Instituição", "Unicatólica · Quixadá - CE"], ["Linguagem da prova de conceito", "Java 17"],
            ["Data", "Dezembro de 2026"]]
    t = Table([[Paragraph(f"<b>{a}</b>", S("CI", alignment=TA_LEFT, textColor=colors.HexColor("#52606D"))),
                Paragraph(b, S("CV", alignment=TA_LEFT, fontSize=10.5))] for a, b in info],
              colWidths=[5.6 * cm, 11 * cm])
    t.setStyle(TableStyle([("LINEBELOW", (0, 0), (-1, -1), 0.5, GRID), ("TOPPADDING", (0, 0), (-1, -1), 6),
                           ("BOTTOMPADDING", (0, 0), (-1, -1), 6), ("LEFTPADDING", (0, 0), (-1, -1), 0)]))
    s += [t, Spacer(1, 1.2 * cm)]
    repo = Table([[Paragraph("<b>Repositório do código-fonte</b>", S("RL", alignment=TA_LEFT, fontSize=9,
                                                                     textColor=colors.HexColor("#52606D")))],
                  [Paragraph(f'<link href="{REPO_URL}" color="#0D47A1"><u>{REPO_URL}</u></link>',
                             S("RU", alignment=TA_LEFT, fontSize=11, fontName="DV-B"))]], colWidths=[16.6 * cm])
    repo.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, -1), LIGHT), ("BOX", (0, 0), (-1, -1), 0.8, ACCENT),
                              ("LEFTPADDING", (0, 0), (-1, -1), 12), ("TOPPADDING", (0, 0), (-1, -1), 8),
                              ("BOTTOMPADDING", (0, 0), (-1, -1), 8)]))
    s += [repo, NextPageTemplate("portrait"), PageBreak()]

    # ================================================================= SUMÁRIO
    s.append(Paragraph("Sumário", S("TOCT", fontName="DV-B", fontSize=17, leading=22, textColor=PRIMARY,
                                    alignment=TA_LEFT, spaceAfter=14)))
    toc = TableOfContents()
    toc.levelStyles = [TOC1, TOC2]
    toc.dotsMinLevel = 0
    s += [toc, PageBreak()]

    # ================================================================= 1 INTRODUÇÃO
    s.append(P("1. Introdução", H1))
    s.append(P("Este documento apresenta o projeto e a prova de conceito de um <b>Sistema de Notificação "
               "Multicanal</b>, desenvolvido como trabalho individual que integra os conteúdos das Aulas 9 a 15: "
               "modelagem UML avançada (estrutural e comportamental) e Padrões de Projeto (<i>Design "
               "Patterns</i>)."))
    s.append(P("O tema foi escolhido entre as sugestões do enunciado (<i>Sistema de Notificação: envio por "
               "e-mail, SMS e push</i>) porque, mesmo com escopo reduzido, reúne naturalmente três problemas "
               "clássicos de design: criar objetos diferentes por meio de uma mesma interface, integrar "
               "bibliotecas com APIs incompatíveis e avisar vários interessados sobre um evento."))
    s.append(P("Organização do documento", H3))
    s += ul(["<b>Etapa 1 (seção 2):</b> definição do problema, requisitos funcionais, diagrama de classes e "
             "diagrama de sequência.",
             "<b>Etapa 2 (seção 3):</b> três padrões de categorias diferentes: Factory Method (criacional), "
             "Adapter (estrutural) e Observer (comportamental), cada um justificado pelo problema que resolve.",
             "<b>Etapa 3 (seção 4):</b> prova de conceito em Java, com os trechos de código explicados, a "
             "saída da execução e os testes automatizados.",
             "<b>Seções 5 a 7:</b> repositório, checklist de conformidade com o enunciado e conclusão."])
    s.append(P("Escolha da linguagem", H3))
    s.append(P("A linguagem escolhida foi <b>Java 17</b>. Interfaces, classes abstratas e tipagem estática "
               "espelham diretamente os diagramas UML e os padrões do catálogo GoF, o que facilita mostrar a "
               "correspondência entre modelo e código. O projeto não usa nenhuma dependência externa e roda "
               "em console em qualquer sistema operacional com JDK 17 ou superior."))

    # ================================================================= 2 ETAPA 1
    s.append(PageBreak())
    s.append(P("2. Etapa 1: Definição e Modelagem UML", H1))
    s.append(P("2.1 Definição do problema", H2))
    s.append(P("Sistemas como portais acadêmicos precisam avisar seus usuários por canais diferentes: um "
               "e-mail de confirmação de matrícula, um SMS de lembrete de prova, uma notificação push de nova "
               "nota. Cada canal é atendido por uma biblioteca de terceiros com API própria: o cliente SMTP "
               "devolve um código numérico (250 ou 550), o gateway de SMS devolve um <font name='DVM'>boolean</font> "
               "e o provedor de push não devolve nada e lança exceção em caso de erro."))
    s.append(P("Sem um design cuidadoso, o código que dispara as notificações se enche de "
               "<font name='DVM'>if/else</font> por canal, fica acoplado às bibliotecas e precisa ser alterado "
               "toda vez que um canal novo é adicionado, além de repetir o fluxo de envio (escolher canal, "
               "validar, entregar, tratar erro) em vários lugares."))
    s.append(P("O módulo projetado resolve isso expondo <b>uma única operação</b>, "
               "<font name='DVM'>dispatch(notification)</font>, que escolhe o canal, entrega a mensagem, "
               "traduz os erros de cada biblioteca para um resultado padronizado e avisa os interessados. "
               "O escopo é propositalmente reduzido: não há persistência, fila nem retentativas, e as "
               "bibliotecas de terceiros são simuladas em console."))

    s.append(P("2.2 Requisitos funcionais", H2))
    s += tbl([["ID", "Requisito"],
              ["RF01", "Enviar uma notificação por <b>e-mail</b> ao endereço do destinatário."],
              ["RF02", "Enviar uma notificação por <b>SMS</b> ao telefone do destinatário (máximo de 160 caracteres)."],
              ["RF03", "Enviar uma notificação <b>push</b> ao dispositivo (token) do destinatário."],
              ["RF04", "Escolher automaticamente o canal a partir do tipo da notificação, sem que o código "
                       "cliente precise conhecer as classes de cada canal."],
              ["RF05", "Validar o dado de contato exigido pelo canal (e-mail, telefone ou token) e informar a "
                       "causa quando faltar ou for recusado."],
              ["RF06", "Devolver, para cada envio, um resultado com status (enviada ou falha) e um detalhe."],
              ["RF07", "Permitir que ouvintes (auditoria, métricas) se inscrevam e cancelem a inscrição para "
                       "receber cada resultado de entrega."],
              ["RF08", "Contabilizar envios com sucesso e falhas por canal."],
              ["RF09", "Permitir a inclusão de um novo canal sem modificar as classes existentes do núcleo "
                       "(apenas criar as novas classes e registrá-las)."]],
             [1.6 * cm, 15.4 * cm])
    s.append(P("Regras de negócio", H3))
    s += ul(["<b>RN01:</b> o texto de um SMS não pode ultrapassar 160 caracteres.",
             "<b>RN02:</b> cada canal exige um dado de contato específico do destinatário.",
             "<b>RN03:</b> uma falha de entrega não interrompe o sistema: é registrada como resultado "
             "<font name='DVM'>FAILED</font> e informada aos ouvintes."])

    # ---- 2.3 diagrama de classes
    s.append(P("2.3 Diagrama de classes", H2))
    s.append(P("O modelo tem <b>22 tipos</b> distribuídos em seis pacotes: <font name='DVM'>domain</font> "
               "(entidades e enums), <font name='DVM'>exception</font>, <font name='DVM'>channel</font> (canais "
               "e bibliotecas externas), <font name='DVM'>factory</font>, <font name='DVM'>observer</font> e "
               "<font name='DVM'>service</font>. Para que todos os atributos tipados e métodos fiquem legíveis, o "
               "diagrama está apresentado em quatro figuras: uma visão geral dos pacotes e relacionamentos e três "
               "detalhamentos. O diagrama completo, em alta resolução, está no Apêndice A."))
    s.append(P("Notação dos relacionamentos", H3))
    s += tbl([["Relacionamento", "Notação", "Onde aparece no modelo"],
              ["Herança", "linha cheia, triângulo vazio", "<font name='DVM'>EmailNotificationSender</font>, "
               "<font name='DVM'>SmsNotificationSender</font> e <font name='DVM'>PushNotificationSender</font> "
               "estendem <font name='DVM'>NotificationSender</font>"],
              ["Realização", "linha tracejada, triângulo vazio", "os três canais implementam "
               "<font name='DVM'>NotificationChannel</font>; os ouvintes implementam "
               "<font name='DVM'>DeliveryListener</font>"],
              ["Composição", "losango preenchido no todo", "cada canal é dono do seu cliente externo "
               "(<font name='DVM'>EmailChannel</font> ◆ <font name='DVM'>SmtpClient</font>, e assim por diante)"],
              ["Agregação", "losango vazio no todo", "<font name='DVM'>NotificationService</font> agrega "
               "remetentes e ouvintes (0..*)"],
              ["Associação", "linha cheia com seta", "<font name='DVM'>Notification</font> → "
               "<font name='DVM'>Recipient</font>; <font name='DVM'>DeliveryResult</font> → "
               "<font name='DVM'>DeliveryStatus</font>"],
              ["Dependência", "linha tracejada com seta", "<font name='DVM'>NotificationSender</font> "
               "«create» <font name='DVM'>NotificationChannel</font>; canais «throws» "
               "<font name='DVM'>DeliveryException</font>"]],
             [3.5 * cm, 4.2 * cm, 9.3 * cm])
    s.append(P("<b>Por que composição e agregação.</b> O cliente da biblioteca (por exemplo, "
               "<font name='DVM'>SmtpClient</font>) é criado junto com o canal, dentro do método fábrica, e não é "
               "compartilhado: seu ciclo de vida pertence ao canal, o que caracteriza <b>composição</b>. Já os "
               "remetentes e ouvintes são criados fora do <font name='DVM'>NotificationService</font> e apenas "
               "registrados nele; continuam existindo independentemente dele, o que caracteriza <b>agregação</b>."))

    s += [NextPageTemplate("landscape"), PageBreak()]
    s += figure(os.path.join(DIAG, "classes-visao-geral.png"),
                "Figura 1: Diagrama de classes, visão geral dos pacotes e relacionamentos.", 26.4 * cm, 15.2 * cm)
    s += [PageBreak()]
    s += figure(os.path.join(DIAG, "classes-factory-observer.png"),
                "Figura 2: Diagrama de classes detalhado, pacotes <i>factory</i> (Factory Method), "
                "<i>observer</i> (Observer) e <i>service</i>.", 26.4 * cm, 15.2 * cm)
    s += [PageBreak()]
    s += figure(os.path.join(DIAG, "classes-adapter.png"),
                "Figura 3: Diagrama de classes detalhado, pacote <i>channel</i> (Adapter) e bibliotecas "
                "externas simuladas.", 26.4 * cm, 12.5 * cm)
    s += [NextPageTemplate("portrait"), PageBreak()]
    s += figure(os.path.join(DIAG, "classes-dominio.png"),
                "Figura 4: Diagrama de classes detalhado, pacotes <i>domain</i> e <i>exception</i>.",
                16.5 * cm, 13 * cm)
    s.append(P("Leitura do pacote de domínio", H3))
    s += ul(["<font name='DVM'>Notification</font> é imutável e guarda o destinatário, o assunto, a mensagem e "
             "o <font name='DVM'>ChannelType</font> escolhido. O destinatário "
             "(<font name='DVM'>Recipient</font>, um <i>record</i>) carrega os três dados de contato; cada canal usa "
             "apenas o seu.",
             "<font name='DVM'>DeliveryResult</font> também é imutável e só pode ser criado pelas fábricas "
             "estáticas <font name='DVM'>success</font> e <font name='DVM'>failure</font>, o que impede "
             "resultados inconsistentes.",
             "<font name='DVM'>DeliveryException</font> é a única exceção verificada que atravessa a fronteira "
             "do canal: cada <i>Adapter</i> converte os erros da sua biblioteca nela."])

    # ---- 2.4 diagrama comportamental
    s.append(CondPageBreak(5.5 * cm))
    s.append(P("2.4 Diagrama comportamental: Diagrama de Sequência", H2))
    s.append(P("Entre as três opções do enunciado, foi escolhido o <b>Diagrama de Sequência</b>, porque o "
               "fluxo mais importante do sistema, o envio de uma notificação, é uma colaboração entre vários "
               "objetos ao longo do tempo. Ele mostra, em particular, o momento exato em que o Factory Method "
               "cria o canal, o trabalho do Adapter e a publicação do resultado para os observadores."))
    s += [NextPageTemplate("landscape"), PageBreak()]
    s += figure(os.path.join(DIAG, "diagrama-sequencia.png"),
                "Figura 5: Diagrama de sequência, envio de uma notificação por e-mail (fluxo com sucesso e "
                "fluxo de falha).", 26.4 * cm, 16.0 * cm)
    s += [NextPageTemplate("portrait"), PageBreak()]
    s.append(P("Descrição do fluxo", H3))
    s += tbl([["Passo", "O que acontece"],
              ["1", "O cliente chama <font name='DVM'>dispatch(notification)</font> em "
                    "<font name='DVM'>NotificationService</font>."],
              ["2", "O serviço procura o remetente no mapa <font name='DVM'>senders</font> usando o tipo de canal "
                    "da notificação, sem nenhum <font name='DVM'>if/else</font>."],
              ["3", "O serviço delega ao remetente encontrado (aqui, "
                    "<font name='DVM'>EmailNotificationSender</font>): <font name='DVM'>send(notification)</font>."],
              ["4", "<font name='DVM'>send()</font> chama o <b>método fábrica</b> "
                    "<font name='DVM'>createChannel()</font>, que a subclasse implementa."],
              ["5", "O remetente concreto cria um <font name='DVM'>EmailChannel</font> com um novo "
                    "<font name='DVM'>SmtpClient</font> (mensagem «create»)."],
              ["6", "<font name='DVM'>send()</font> chama <font name='DVM'>deliver(notification)</font> no canal "
                    "criado, sem saber qual canal é."],
              ["7", "O <i>Adapter</i> valida o e-mail e chama <font name='DVM'>sendMail</font> na biblioteca, "
                    "que devolve o código 250 (aceito) ou 550 (recusado)."],
              ["alt", "<b>[código = 250]</b>: o canal retorna normalmente. <b>[código ≠ 250]</b>: o canal lança "
                      "<font name='DVM'>DeliveryException</font>."],
              ["8", "O remetente converte o desfecho em <font name='DVM'>DeliveryResult.success</font> ou "
                    "<font name='DVM'>DeliveryResult.failure</font>."],
              ["9", "O resultado volta ao serviço."],
              ["10", "<b>Loop:</b> o serviço chama <font name='DVM'>onDelivery(result)</font> em cada ouvinte "
                     "inscrito (auditoria, métricas)."],
              ["11", "O serviço devolve o resultado ao cliente. Em nenhum momento uma falha de entrega vira "
                     "exceção para o cliente (RN03)."]],
             [1.5 * cm, 15.5 * cm])

    # ================================================================= 3 ETAPA 2
    s.append(PageBreak())
    s.append(P("3. Etapa 2: Aplicação de Padrões de Projeto", H1))
    s.append(P("3.1 Seleção de padrões", H2))
    s.append(P("Foram selecionados <b>três padrões de três categorias diferentes</b> (o enunciado exige no "
               "mínimo dois). Eles não foram escolhidos por estarem na lista: cada um responde a um problema "
               "concreto e distinto do design do sistema, e os três colaboram no mesmo fluxo (Figura 5)."))
    s += tbl([["Padrão", "Categoria", "Problema do design que resolve", "Onde está no modelo"],
              ["<b>Factory Method</b>", "Criacional", "O fluxo de envio é o mesmo para todos os canais, mas o "
               "objeto concreto a criar varia; instanciar canais com <font name='DVM'>if/else</font> acopla o "
               "serviço a todas as classes concretas.",
               "<font name='DVM'>NotificationSender</font> e subclasses"],
              ["<b>Adapter</b>", "Estrutural", "Três bibliotecas de terceiros com APIs incompatíveis, que não "
               "podemos alterar, precisam ser usadas como se fossem uma só.",
               "<font name='DVM'>EmailChannel</font>, <font name='DVM'>SmsChannel</font>, "
               "<font name='DVM'>PushChannel</font>"],
              ["<b>Observer</b>", "Comportamental", "Vários interessados (auditoria, métricas, no futuro "
               "alertas) precisam saber de cada resultado sem que o serviço dependa deles.",
               "<font name='DVM'>DeliveryListener</font> e <font name='DVM'>NotificationService</font>"]],
             [2.6 * cm, 2.9 * cm, 7.0 * cm, 4.5 * cm])

    # ---- 3.2 Factory Method
    s.append(P("3.2 Factory Method (criacional)", H2))
    s.append(P("O problema que ele resolve", H3))
    s.append(P("Todo envio segue os mesmos passos: conferir se a notificação é do canal certo, criar o canal, "
               "entregar e converter o desfecho em resultado. O que muda de um canal para outro é apenas "
               "<i>qual objeto de canal é criado</i>. Se o serviço instanciasse os canais diretamente, teria "
               "um trecho como este:"))
    s += code("if (type == ChannelType.EMAIL)      channel = new EmailChannel(new SmtpClient());\n"
              "else if (type == ChannelType.SMS)    channel = new SmsChannel(new SmsGatewayClient());\n"
              "else if (type == ChannelType.PUSH)   channel = new PushChannel(new PushProviderClient());\n"
              "// ...e o fluxo de envio repetido ou espalhado em cada ramo",
              "Trecho ilustrativo da alternativa rejeitada (não faz parte do projeto).")
    s.append(P("Esse desenho traz três problemas: o serviço fica <b>acoplado</b> a todas as classes concretas "
               "e às suas bibliotecas; cada novo canal obriga a <b>modificar código que já funciona</b> "
               "(violação do princípio Aberto/Fechado); e o fluxo de envio tende a ser <b>duplicado</b>."))
    s.append(P("A solução proposta pelo padrão", H3))
    s.append(P("A classe abstrata <font name='DVM'>NotificationSender</font> (<i>Creator</i>) implementa uma "
               "única vez o fluxo de envio, em <font name='DVM'>send()</font>, e declara o método abstrato "
               "<font name='DVM'>createChannel()</font>, o <b>método fábrica</b>. Cada subclasse "
               "(<i>Creator</i> concreto) decide qual canal criar. O serviço passa a depender apenas da "
               "abstração: para cada tipo de canal ele guarda um remetente e chama "
               "<font name='DVM'>send()</font>."))
    s += tbl([["Papel no padrão", "Classe no projeto"],
              ["Product (produto)", "<font name='DVM'>NotificationChannel</font> (interface)"],
              ["Concrete Product", "<font name='DVM'>EmailChannel</font>, <font name='DVM'>SmsChannel</font>, "
                                   "<font name='DVM'>PushChannel</font>"],
              ["Creator", "<font name='DVM'>NotificationSender</font> (abstrata; "
                          "<font name='DVM'>send()</font> + <font name='DVM'>createChannel()</font>)"],
              ["Concrete Creator", "<font name='DVM'>EmailNotificationSender</font>, "
                                   "<font name='DVM'>SmsNotificationSender</font>, "
                                   "<font name='DVM'>PushNotificationSender</font>"],
              ["Cliente", "<font name='DVM'>NotificationService</font>"]],
             [4.5 * cm, 12.5 * cm])
    s += note("<b>Diferença para uma fábrica simples.</b> Uma fábrica simples concentraria um "
              "<font name='DVM'>switch</font> em uma classe central, que continuaria precisando ser editada a "
              "cada canal novo. No Factory Method a decisão fica <b>distribuída nas subclasses</b>: adicionar um "
              "canal é criar uma subclasse, não editar uma existente. O custo é uma classe a mais por canal.")

    # ---- 3.3 Adapter
    s.append(P("3.3 Adapter (estrutural)", H2))
    s.append(P("O problema que ele resolve", H3))
    s.append(P("As três bibliotecas de envio foram escritas por terceiros, cada uma com sua própria forma de "
               "ser chamada e de sinalizar erro, e não temos como alterá-las:"))
    s += tbl([["Biblioteca", "Como é chamada", "Como sinaliza erro"],
              ["<font name='DVM'>SmtpClient</font>", "<font name='DVM'>int sendMail(to, subject, body)</font>",
               "devolve o código 550 em vez de 250"],
              ["<font name='DVM'>SmsGatewayClient</font>", "<font name='DVM'>boolean postMessage(number, text)</font>",
               "devolve <font name='DVM'>false</font>"],
              ["<font name='DVM'>PushProviderClient</font>",
               "<font name='DVM'>void pushToDevice(token, payload)</font>",
               "lança <font name='DVM'>IllegalArgumentException</font>"]],
             [4.2 * cm, 7 * cm, 5.8 * cm])
    s.append(P("Se o remetente chamasse as bibliotecas diretamente, precisaria conhecer três APIs e três "
               "modos de falha, e o Factory Method não teria um produto comum para devolver."))
    s.append(P("A solução proposta pelo padrão", H3))
    s.append(P("Define-se a interface alvo <font name='DVM'>NotificationChannel</font> (<i>Target</i>) e, para "
               "cada biblioteca (<i>Adaptee</i>), uma classe adaptadora que a implementa: "
               "<font name='DVM'>EmailChannel</font>, <font name='DVM'>SmsChannel</font> e "
               "<font name='DVM'>PushChannel</font>. Cada adaptador <b>traduz a chamada</b> "
               "(<font name='DVM'>deliver</font> vira <font name='DVM'>sendMail</font>, "
               "<font name='DVM'>postMessage</font> ou <font name='DVM'>pushToDevice</font>) e <b>traduz o erro</b> "
               "(código 550, <font name='DVM'>false</font> ou exceção) em uma única "
               "<font name='DVM'>DeliveryException</font>. O restante do sistema só enxerga a interface."))
    s.append(P("O Factory Method e o Adapter se complementam: o primeiro decide <i>qual</i> adaptador criar; "
               "o segundo garante que todos eles falem a mesma língua."))

    # ---- 3.4 Observer
    s.append(P("3.4 Observer (comportamental)", H2))
    s.append(P("O problema que ele resolve", H3))
    s.append(P("A cada envio, mais de um interessado precisa saber do resultado: a <b>auditoria</b> registra o "
               "que aconteceu e as <b>métricas</b> contam sucessos e falhas por canal; no futuro poderiam existir "
               "alertas de falha ou gravação em banco. Se o serviço chamasse cada um deles explicitamente, "
               "ficaria acoplado a todos e precisaria ser modificado a cada novo interessado, misturando a "
               "responsabilidade de entregar com a de reagir ao resultado."))
    s.append(P("A solução proposta pelo padrão", H3))
    s.append(P("O <font name='DVM'>NotificationService</font> atua como <i>Subject</i>: mantém uma lista de "
               "<font name='DVM'>DeliveryListener</font> (<i>Observer</i>) e, ao terminar cada envio, chama "
               "<font name='DVM'>onDelivery(result)</font> em todos. "
               "<font name='DVM'>ConsoleAuditListener</font> e <font name='DVM'>MetricsListener</font> são "
               "observadores concretos. Para ganhar um novo comportamento basta escrever um ouvinte e chamar "
               "<font name='DVM'>subscribe</font>; o serviço não muda. Também é possível cancelar a inscrição "
               "(<font name='DVM'>unsubscribe</font>) em tempo de execução."))
    s += tbl([["Papel no padrão", "Classe no projeto"],
              ["Subject", "<font name='DVM'>NotificationService</font> (<font name='DVM'>subscribe</font>, "
                          "<font name='DVM'>unsubscribe</font>, <font name='DVM'>publish</font>)"],
              ["Observer", "<font name='DVM'>DeliveryListener</font> (interface)"],
              ["Concrete Observer", "<font name='DVM'>ConsoleAuditListener</font>, "
                                    "<font name='DVM'>MetricsListener</font>"]],
             [4.5 * cm, 12.5 * cm])

    # ================================================================= 4 ETAPA 3
    s.append(PageBreak())
    s.append(P("4. Etapa 3: Implementação (Prova de Conceito)", H1))
    s.append(P("4.1 Padrão implementado e estrutura do projeto", H2))
    s.append(P("O padrão escolhido para a implementação, como exige o enunciado, é o <b>Factory Method</b>. "
               "Como o Adapter e o Observer são necessários para que o fluxo funcione de ponta a ponta "
               "(sem o Adapter não há canais utilizáveis, e sem o Observer não há auditoria nem métricas), eles "
               "também estão implementados e aparecem nos trechos abaixo, identificados como complementares. "
               "É um projeto de console, sem interface gráfica, em Java 17 e sem dependências externas."))
    s.append(XPreformatted(
        escape("src/main/java/br/unicatolica/notificacoes/\n"
               "├── Main.java                demonstração em console\n"
               "├── domain/                  Notification, Recipient, DeliveryResult e enums\n"
               "├── exception/               DeliveryException\n"
               "├── channel/                 NotificationChannel + Email/Sms/PushChannel (Adapters)\n"
               "│   └── external/            SmtpClient, SmsGatewayClient, PushProviderClient (simulados)\n"
               "├── factory/                 NotificationSender + Email/Sms/PushNotificationSender\n"
               "├── observer/                DeliveryListener, ConsoleAuditListener, MetricsListener\n"
               "└── service/                 NotificationService\n"
               "src/test/java/...            NotificationSystemTest (12 cenários)\n"
               "scripts/                     build.sh e build.bat\n"
               "docs/                        diagramas UML, geradores e saída da execução"), CODE))
    s.append(Paragraph("Estrutura de pastas do repositório.", CAPL))

    s.append(P("4.2 Código-fonte comentado", H2))
    s.append(P("Os trechos a seguir foram extraídos diretamente dos arquivos do repositório (as declarações "
               "<font name='DVM'>package</font> e <font name='DVM'>import</font> foram omitidas por brevidade).",
               B))

    s.append(P("a) Product: a interface comum dos canais", H3))
    s += code(read_java("channel/NotificationChannel.java"),
              "Trecho 1: <font name='DVM'>channel/NotificationChannel.java</font>")
    s.append(P("É o <i>Product</i> do Factory Method e também o <i>Target</i> do Adapter. Tudo que o resto do "
               "sistema sabe sobre um canal é que ele tem um tipo e sabe entregar uma notificação, podendo "
               "falhar com <font name='DVM'>DeliveryException</font>."))

    s.append(P("b) Creator: o fluxo único e o método fábrica", H3))
    s += code(read_java("factory/NotificationSender.java", start="public abstract class"),
              "Trecho 2: <font name='DVM'>factory/NotificationSender.java</font> (Creator)")
    s += ul(["<b><font name='DVM'>createChannel()</font></b> é o <b>método fábrica</b>: abstrato e "
             "<font name='DVM'>protected</font>. A classe base não sabe qual canal será criado.",
             "<b><font name='DVM'>send()</font></b> é <font name='DVM'>final</font>: o fluxo (verificar o tipo, "
             "criar, entregar, converter em resultado) existe em um único lugar e nenhuma subclasse pode "
             "alterá-lo. Ele chama <font name='DVM'>createChannel()</font> e usa o resultado pela interface "
             "<font name='DVM'>NotificationChannel</font>.",
             "O <font name='DVM'>catch</font> converte <font name='DVM'>DeliveryException</font> em "
             "<font name='DVM'>DeliveryResult.failure</font>: o chamador nunca recebe exceção de entrega (RN03).",
             "A primeira verificação impede que, por engano, uma notificação de SMS seja enviada pelo "
             "remetente de e-mail."])

    s.append(P("c) Creator concreto: a decisão sobre qual canal criar", H3))
    s += code(read_java("factory/EmailNotificationSender.java"),
              "Trecho 3: <font name='DVM'>factory/EmailNotificationSender.java</font> (Concrete Creator)")
    s.append(P("Esta é toda a responsabilidade de um <i>Creator</i> concreto: declarar o tipo que atende e "
               "implementar o método fábrica, criando o <i>Concrete Product</i> "
               "(<font name='DVM'>EmailChannel</font>) com a sua biblioteca. "
               "<font name='DVM'>SmsNotificationSender</font> e <font name='DVM'>PushNotificationSender</font> "
               "têm exatamente a mesma forma, cada um devolvendo o seu canal."))

    s.append(P("d) Cliente: escolha do remetente sem <i>if/else</i>", H3))
    s += code(read_java("service/NotificationService.java", start="public class", end=None),
              "Trecho 4: <font name='DVM'>service/NotificationService.java</font> (cliente do Factory Method e "
              "Subject do Observer)")
    s += ul(["Os remetentes ficam em um <font name='DVM'>EnumMap</font> indexado pelo "
             "<font name='DVM'>ChannelType</font>. Em <font name='DVM'>dispatch()</font>, "
             "<font name='DVM'>senders.get(...)</font> substitui qualquer cadeia de "
             "<font name='DVM'>if/else</font> ou <font name='DVM'>switch</font> sobre o tipo.",
             "O serviço depende só de <font name='DVM'>NotificationSender</font> (abstração). Ele não importa "
             "nenhuma classe de canal nem de biblioteca externa.",
             "Se o canal não foi registrado, o resultado é uma falha com mensagem clara, em vez de uma "
             "exceção inesperada.",
             "<b>(Observer)</b> <font name='DVM'>subscribe</font>, <font name='DVM'>unsubscribe</font> e "
             "<font name='DVM'>publish</font> implementam o papel de <i>Subject</i>; a lista é uma "
             "<font name='DVM'>CopyOnWriteArrayList</font>, que permite inscrever e cancelar durante a "
             "notificação sem erro de concorrência."])

    s.append(P("e) Complementar, Adapter: traduzindo a biblioteca para a interface", H3))
    s += code(read_java("channel/EmailChannel.java", start="public class", end=None),
              "Trecho 5: <font name='DVM'>channel/EmailChannel.java</font> (Adapter)")
    s.append(P("<font name='DVM'>EmailChannel</font> implementa <font name='DVM'>NotificationChannel</font> e "
               "<i>adapta</i> o <font name='DVM'>SmtpClient</font>: valida o e-mail do destinatário, chama "
               "<font name='DVM'>sendMail</font> e traduz o código numérico em uma "
               "<font name='DVM'>DeliveryException</font> quando diferente de 250. "
               "<font name='DVM'>SmsChannel</font> e <font name='DVM'>PushChannel</font> fazem o equivalente "
               "para o booleano do gateway e para a exceção do provedor de push."))

    s.append(P("f) Complementar, Observer: a interface e um ouvinte concreto", H3))
    s += code(read_java("observer/DeliveryListener.java") + "\n\n" +
              read_java("observer/ConsoleAuditListener.java", start="public class", end=None),
              "Trecho 6: <font name='DVM'>observer/DeliveryListener.java</font> e "
              "<font name='DVM'>observer/ConsoleAuditListener.java</font>")
    s.append(P("O ouvinte só conhece o resultado da entrega, não o serviço nem os canais. "
               "<font name='DVM'>MetricsListener</font> segue a mesma interface e acumula os contadores por canal."))

    s.append(P("g) Montagem do sistema", H3))
    s += code(read_java("Main.java", start="NotificationService service = new", end="service.subscribe(metrics);"),
              "Trecho 7: <font name='DVM'>Main.java</font> (montagem)")
    s.append(P("É o único ponto que conhece as classes concretas: registra um remetente por canal e inscreve "
               "os dois ouvintes. Depois disso, o envio é sempre <font name='DVM'>service.dispatch(n)</font>."))

    s.append(P("4.3 Como estender: novo canal sem alterar o núcleo", H2))
    s.append(P("Para adicionar, por exemplo, um canal de WhatsApp: (1) acrescentar o valor "
               "<font name='DVM'>WHATSAPP</font> ao enum <font name='DVM'>ChannelType</font>; (2) criar o "
               "<i>Adapter</i> <font name='DVM'>WhatsAppChannel</font>; (3) criar "
               "<font name='DVM'>WhatsAppNotificationSender extends NotificationSender</font> implementando "
               "<font name='DVM'>createChannel()</font>; (4) registrar com "
               "<font name='DVM'>service.registerSender(new WhatsAppNotificationSender())</font>. "
               "<font name='DVM'>NotificationService</font> e <font name='DVM'>NotificationSender</font> "
               "permanecem intactos: é o princípio Aberto/Fechado, a vantagem concreta do padrão."))

    s.append(P("4.4 Execução da prova de conceito", H2))
    s.append(P("A demonstração envia seis notificações: três válidas para Maria (uma por canal) e três "
               "inválidas para João (e-mail sem arroba, sem telefone e token de push inválido). Saída real da "
               "execução (os identificadores curtos da auditoria variam a cada execução):"))
    with open(os.path.join(ROOT, "docs", "saida-console.txt"), encoding="utf-8") as f:
        console = f.read().rstrip()
    s.append(KeepTogether([
        XPreformatted(escape(console), ParagraphStyle("CON", parent=CODE, fontSize=6.7, leading=8.9,
                                                      backColor=colors.HexColor("#0F172A"),
                                                      textColor=colors.HexColor("#E2E8F0"),
                                                      borderColor=colors.HexColor("#0F172A"))),
        Paragraph("Saída do console ao executar <font name='DVM'>Main</font>.", CAPL)]))
    s.append(P("Observe que cada falha tem uma causa específica (código 550 do SMTP, ausência de telefone, "
               "token recusado pelo provedor), que o fluxo continua após cada falha e que as métricas no final "
               "(Observer) refletem exatamente o que a auditoria registrou."))

    s.append(P("4.5 Testes automatizados", H2))
    s.append(P("O arquivo <font name='DVM'>NotificationSystemTest</font> executa 12 cenários sem depender de "
               "bibliotecas externas e termina com código de saída diferente de zero se algum falhar. "
               "Resultado da última execução: <b>12 passaram, 0 falharam</b>."))
    s += tbl([["Grupo", "Cenários verificados"],
              ["Canais (Adapter)", "e-mail válido; e-mail recusado pelo SMTP (código 550); e-mail ausente; SMS "
                                   "válido; SMS acima de 160 caracteres; push válido; push com token inválido"],
              ["Factory Method", "remetente recusa notificação de outro canal; serviço falha com mensagem clara "
                                 "para canal não registrado"],
              ["Observer", "ouvinte recebe cada resultado; <font name='DVM'>unsubscribe</font> interrompe as "
                           "notificações; métricas contam envios e falhas por canal"]],
             [4 * cm, 13 * cm])

    s.append(P("4.6 Como executar", H2))
    s.append(P("Requisito: JDK 17 ou superior. Com o repositório clonado, na raiz do projeto:"))
    s += code("# Windows\nscripts\\build.bat\n\n# Linux / macOS / Git Bash\n./scripts/build.sh",
              "Os scripts compilam, executam os testes e rodam a demonstração.")

    # ================================================================= 5 REPOSITÓRIO
    s.append(CondPageBreak(6 * cm))
    s.append(P("5. Repositório", H1))
    s.append(P("O código-fonte completo, os diagramas e o <font name='DVM'>README</font> estão publicados no "
               "repositório abaixo (o mesmo link consta na capa):"))
    s.append(P(f'<link href="{REPO_URL}" color="#0D47A1"><u>{REPO_URL}</u></link>',
               S("RUL", fontName="DV-B", fontSize=11, alignment=TA_LEFT, spaceAfter=8)))
    s.append(P("O repositório contém: o código-fonte em <font name='DVM'>src/main</font>, os testes em "
               "<font name='DVM'>src/test</font>, os scripts de compilação em <font name='DVM'>scripts/</font>, "
               "os diagramas UML (imagens e fontes) em <font name='DVM'>docs/diagrams/</font>, a saída da "
               "execução, o <font name='DVM'>README.md</font> com instruções, o "
               "<font name='DVM'>.gitignore</font> e a licença MIT."))

    # ================================================================= 6 CHECKLIST
    s.append(CondPageBreak(7 * cm))
    s.append(P("6. Checklist de conformidade com o enunciado", H1))
    s += tbl([["Item do checklist", "Onde está", "Situação"],
              ["Etapa 1: definição do problema e requisitos funcionais", "Seção 2.1 e 2.2", "Atendido"],
              ["Etapa 1: diagrama de classes (atributos tipados, métodos, relacionamentos)",
               "Seção 2.3, Figuras 1 a 4 e Apêndice A", "Atendido"],
              ["Etapa 1: diagrama comportamental (Sequência)", "Seção 2.4, Figura 5", "Atendido"],
              ["Etapa 2: mínimo de 2 padrões de categorias diferentes", "Seção 3.1 (criacional, estrutural e "
               "comportamental)", "Atendido (3 padrões)"],
              ["Etapa 2: problema resolvido e solução de cada padrão", "Seções 3.2, 3.3 e 3.4", "Atendido"],
              ["Etapa 3: 1 padrão implementado em código", "Seção 4 (Factory Method; também Adapter e Observer)",
               "Atendido"],
              ["Etapa 3: trechos relevantes no PDF com explicações", "Seção 4.2, Trechos 1 a 7", "Atendido"],
              ["Link do repositório dentro do PDF", "Capa e Seção 5", "Atendido"]],
             [8.3 * cm, 5.7 * cm, 3 * cm])

    # ================================================================= 7 CONCLUSÃO
    s.append(CondPageBreak(7 * cm))
    s.append(P("7. Conclusão", H1))
    s.append(P("O projeto mostra que os padrões foram aplicados por necessidade de design, não por "
               "formalidade: o <b>Factory Method</b> removeu a decisão sobre qual canal criar do código "
               "cliente e concentrou o fluxo de envio em um só lugar; o <b>Adapter</b> permitiu usar três "
               "bibliotecas incompatíveis, que não podemos modificar, por uma interface única, com tratamento "
               "de erro uniforme; e o <b>Observer</b> desacoplou a entrega das reações a ela, como auditoria e "
               "métricas."))
    s.append(P("O resultado é um núcleo <b>aberto para extensão e fechado para modificação</b>: um novo canal "
               "ou um novo ouvinte entra no sistema sem alterar o código já testado. Como contrapartida, o "
               "design tem mais classes do que uma solução com <font name='DVM'>if/else</font>, um custo "
               "aceitável quando se espera que os canais e os interessados evoluam."))
    s.append(P("Referências", H3))
    s += ul(["GAMMA, E.; HELM, R.; JOHNSON, R.; VLISSIDES, J. <i>Design Patterns: Elements of Reusable "
             "Object-Oriented Software</i>. Addison-Wesley, 1994.",
             "FOWLER, M. <i>UML Distilled: A Brief Guide to the Standard Object Modeling Language</i>. "
             "3. ed. Addison-Wesley, 2003.",
             "Material das Aulas 9 a 15 da disciplina (Unicatólica)."])

    # ================================================================= APÊNDICE A
    s.append(PageBreak())
    s.append(P("Apêndice A: Diagrama de classes completo", H1))
    s.append(P("Versão única com todas as classes, atributos, métodos e relacionamentos. A imagem está em "
               "alta resolução; use o zoom do leitor de PDF para ler os detalhes.", B))
    s.append(fit_image(FULL_DIAGRAM, 17 * cm, 21.2 * cm))

    # Mantém cada subtítulo junto do bloco de código que ele apresenta
    merged = []
    for item in s:
        if (merged and isinstance(item, KeepTogether) and isinstance(merged[-1], Paragraph)
                and merged[-1].style.name == "H3"):
            merged[-1] = KeepTogether([merged[-1]] + list(item._content))
        else:
            merged.append(item)
    doc.multiBuild(merged)
    print("PDF gerado:", OUT)


if __name__ == "__main__":
    build()
