from io import BytesIO
from xml.sax.saxutils import escape

from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer

from app.models.entities import Avaliacao, AvaliacaoQuestao, Curso, Disciplina
from app.models.enums import TipoQuestao
from app.schemas.api import TemplateLayout


class GeradorPdf:
    def gerar(
        self,
        avaliacao: Avaliacao,
        curso: Curso,
        disciplina: Disciplina,
        questoes: list[AvaliacaoQuestao],
        layout: TemplateLayout,
    ) -> bytes:
        buffer = BytesIO()
        margem = layout.margem_mm * mm
        documento = SimpleDocTemplate(
            buffer, pagesize=A4, topMargin=margem, bottomMargin=margem,
            leftMargin=margem, rightMargin=margem, title=layout.titulo,
        )
        fonte = layout.tamanho_fonte
        corpo = ParagraphStyle("Corpo", fontName="Helvetica", fontSize=fonte, leading=fonte * 1.35)
        titulo = ParagraphStyle(
            "Titulo", parent=corpo, fontName="Helvetica-Bold", fontSize=fonte + 5, leading=(fonte + 5) * 1.2,
        )
        elementos = [self.paragrafo(f"{layout.titulo} — {avaliacao.tipo.value}", titulo), Spacer(1, 10)]
        if layout.cabecalho:
            elementos.append(self.paragrafo(layout.cabecalho, corpo))
        elementos.extend([
            self.paragrafo(f"Curso: {curso.nome} | Disciplina: {disciplina.nome}", corpo),
            self.paragrafo(f"Docente: {avaliacao.docente} | Semestre: {avaliacao.semestre}", corpo),
            self.paragrafo(
                f"Data da prova: {avaliacao.data_avaliacao:%d/%m/%Y} | "
                f"Elaboração: {avaliacao.data_elaboracao:%d/%m/%Y}", corpo
            ),
        ])
        if layout.exibir_pontuacao:
            elementos.append(self.paragrafo(f"Valor total: {avaliacao.valor_total:.2f}", corpo))

        for associacao in questoes:
            questao = associacao.questao
            pontos = f" ({associacao.valor:.2f} ponto(s))" if layout.exibir_pontuacao else ""
            elementos.extend([
                Spacer(1, 12),
                self.paragrafo(f"{associacao.posicao}. {questao.enunciado}{pontos}", corpo),
            ])
            if questao.tipo == TipoQuestao.MULTIPLA_ESCOLHA:
                elementos.extend(
                    self.paragrafo(f"({opcao.posicao}) {opcao.texto}", corpo) for opcao in questao.alternativas
                )
            else:
                elementos.extend(
                    self.paragrafo("_________________________________", corpo) for _ in range(layout.linhas_resposta)
                )
        if layout.rodape:
            elementos.extend([Spacer(1, 12), self.paragrafo(layout.rodape, corpo)])
        documento.build(elementos)
        return buffer.getvalue()

    @staticmethod
    def paragrafo(texto: str, estilo: ParagraphStyle) -> Paragraph:
        return Paragraph(escape(texto).replace("\n", "<br/>"), estilo)
