import os
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import cm
from reportlab.lib import colors
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, HRFlowable
from reportlab.lib.enums import TA_CENTER

def gerar_pdf(prontuario: dict, caminho: str):
    os.makedirs(os.path.dirname(caminho), exist_ok=True)
    doc = SimpleDocTemplate(caminho, pagesize=A4,
                            rightMargin=2*cm, leftMargin=2*cm,
                            topMargin=2*cm, bottomMargin=2*cm)

    styles = getSampleStyleSheet()
    cor_primaria = colors.HexColor("#1B4F72")
    cor_secundaria = colors.HexColor("#2E86C1")

    s_titulo = ParagraphStyle("titulo", fontSize=18, textColor=cor_primaria,
                               spaceAfter=4, alignment=TA_CENTER, fontName="Helvetica-Bold")
    s_sub = ParagraphStyle("sub", fontSize=11, textColor=cor_secundaria,
                            spaceAfter=8, alignment=TA_CENTER)
    s_secao = ParagraphStyle("secao", fontSize=12, textColor=cor_primaria,
                              spaceBefore=12, spaceAfter=4, fontName="Helvetica-Bold")
    s_corpo = ParagraphStyle("corpo", fontSize=10, spaceAfter=4, leading=14)

    el = []
    el.append(Paragraph("🏥 Clínica Vida+", s_titulo))
    el.append(Paragraph("Prontuário Médico", s_sub))
    el.append(HRFlowable(width="100%", thickness=2, color=cor_primaria))
    el.append(Spacer(1, 0.4*cm))

    pac = prontuario.get("paciente", {})
    tabela = [
        ["Paciente", pac.get("nome", "Não informado")],
        ["Idade", pac.get("idade", "Não informado")],
        ["Sexo", pac.get("sexo", "Não informado")],
        ["Data", prontuario.get("data_consulta", "Não informado")],
        ["Médico", prontuario.get("medico_responsavel", "Não informado")],
    ]
    t = Table(tabela, colWidths=[4*cm, 13*cm])
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (0, -1), cor_primaria),
        ("TEXTCOLOR", (0, 0), (0, -1), colors.white),
        ("FONTNAME", (0, 0), (0, -1), "Helvetica-Bold"),
        ("FONTSIZE", (0, 0), (-1, -1), 10),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.lightgrey),
        ("PADDING", (0, 0), (-1, -1), 6),
        ("ROWBACKGROUNDS", (1, 0), (1, -1), [colors.HexColor("#EBF5FB"), colors.white]),
    ]))
    el.append(t)

    def secao(titulo, conteudo):
        el.append(Paragraph(titulo, s_secao))
        el.append(HRFlowable(width="100%", thickness=0.5, color=cor_secundaria))
        el.append(Spacer(1, 0.2*cm))
        if isinstance(conteudo, list):
            for item in conteudo:
                el.append(Paragraph(f"• {item}", s_corpo))
        else:
            el.append(Paragraph(str(conteudo or "Não informado"), s_corpo))

    secao("Queixa Principal", prontuario.get("queixa_principal"))
    secao("Histórico", prontuario.get("historico"))
    secao("Hipótese Diagnóstica", prontuario.get("hipotese_diagnostica"))

    conduta = prontuario.get("conduta", {})
    secao("Medicamentos", conduta.get("medicamentos", []))
    secao("Exames Solicitados", conduta.get("exames_solicitados", []))
    secao("Orientações", conduta.get("orientacoes"))
    secao("Retorno", prontuario.get("retorno"))
    secao("Observações", prontuario.get("observacoes"))

    doc.build(el)