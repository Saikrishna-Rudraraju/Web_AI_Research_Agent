"""Combines all source summaries into one final structured report."""
import io

from reportlab.lib import colors
from reportlab.lib.pagesizes import LETTER
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.platypus import (
    ListFlowable,
    ListItem,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)

from app.providers.llm.base import LLMClient
from app.schemas.schemas import FinalReport, ResearchPlan, SourceSummary


def _escape(text: str) -> str:
    """Escape characters reportlab's Paragraph would otherwise interpret
    as (mini-)HTML markup, since report content comes from an LLM and may
    contain literal <, >, or & characters."""
    return text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


class ReportService:
    def __init__(self, llm_client: LLMClient) -> None:
        self.llm_client = llm_client

    async def generate(
        self, question: str, plan: ResearchPlan, summaries: list[SourceSummary]
    ) -> FinalReport:
        return await self.llm_client.generate_report(question=question, plan=plan, summaries=summaries)

    @staticmethod
    def to_markdown(question: str, report: FinalReport) -> str:
        lines = [f"# {report.title}", "", f"**Research question:** {question}", ""]
        lines += ["## Executive Summary", "", report.executive_summary, ""]

        if report.key_findings:
            lines += ["## Key Findings", ""]
            lines += [f"- {point}" for point in report.key_findings]
            lines.append("")

        if report.comparison_table:
            lines += ["## Comparison", ""]
            headers = list(report.comparison_table[0].keys())
            lines.append("| " + " | ".join(headers) + " |")
            lines.append("| " + " | ".join(["---"] * len(headers)) + " |")
            for row in report.comparison_table:
                lines.append("| " + " | ".join(str(row.get(h, "")) for h in headers) + " |")
            lines.append("")

        if report.advantages:
            lines += ["## Advantages", ""]
            lines += [f"- {a}" for a in report.advantages]
            lines.append("")

        if report.disadvantages:
            lines += ["## Disadvantages", ""]
            lines += [f"- {d}" for d in report.disadvantages]
            lines.append("")

        lines += ["## Recommendation", "", report.recommendation, ""]

        if report.source_references:
            lines += ["## Sources", ""]
            for ref in report.source_references:
                num = ref.get("number", "?")
                title = ref.get("title", "Untitled")
                url = ref.get("url", "")
                lines.append(f"{num}. [{title}]({url})")

        return "\n".join(lines)

    @staticmethod
    def to_pdf_bytes(question: str, report: FinalReport) -> bytes:
        """Renders the report as a formatted PDF, built directly from the
        structured FinalReport fields (not by converting the Markdown
        version) so tables and lists get proper PDF layout rather than
        raw pipe-delimited text."""
        buffer = io.BytesIO()
        doc = SimpleDocTemplate(
            buffer,
            pagesize=LETTER,
            topMargin=0.75 * inch,
            bottomMargin=0.75 * inch,
            leftMargin=0.75 * inch,
            rightMargin=0.75 * inch,
        )

        styles = getSampleStyleSheet()
        title_style = ParagraphStyle(
            "ReportTitle", parent=styles["Title"], fontSize=18, spaceAfter=6
        )
        question_style = ParagraphStyle(
            "Question", parent=styles["Normal"], fontSize=10, textColor=colors.HexColor("#4b5468"), spaceAfter=16
        )
        heading_style = ParagraphStyle(
            "SectionHeading",
            parent=styles["Heading2"],
            fontSize=12,
            textColor=colors.HexColor("#0a4f4f"),
            spaceBefore=16,
            spaceAfter=8,
        )
        body_style = ParagraphStyle("Body", parent=styles["Normal"], fontSize=10, leading=15)
        link_style = ParagraphStyle(
            "Link", parent=styles["Normal"], fontSize=9, textColor=colors.HexColor("#0f6e6e")
        )

        elements = []
        elements.append(Paragraph(_escape(report.title), title_style))
        elements.append(Paragraph(f"<b>Research question:</b> {_escape(question)}", question_style))

        elements.append(Paragraph("EXECUTIVE SUMMARY", heading_style))
        elements.append(Paragraph(_escape(report.executive_summary), body_style))

        if report.key_findings:
            elements.append(Paragraph("KEY FINDINGS", heading_style))
            elements.append(
                ListFlowable(
                    [ListItem(Paragraph(_escape(point), body_style)) for point in report.key_findings],
                    bulletType="bullet",
                )
            )

        if report.comparison_table:
            elements.append(Paragraph("COMPARISON", heading_style))
            headers = list(report.comparison_table[0].keys())
            table_data = [[Paragraph(f"<b>{_escape(str(h))}</b>", body_style) for h in headers]]
            for row in report.comparison_table:
                table_data.append(
                    [Paragraph(_escape(str(row.get(h, ""))), body_style) for h in headers]
                )
            table = Table(table_data, repeatRows=1)
            table.setStyle(
                TableStyle(
                    [
                        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#faf9f5")),
                        ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#dedad0")),
                        ("VALIGN", (0, 0), (-1, -1), "TOP"),
                        ("TOPPADDING", (0, 0), (-1, -1), 6),
                        ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
                        ("LEFTPADDING", (0, 0), (-1, -1), 6),
                    ]
                )
            )
            elements.append(table)
            elements.append(Spacer(1, 8))

        if report.advantages:
            elements.append(Paragraph("ADVANTAGES", heading_style))
            elements.append(
                ListFlowable(
                    [ListItem(Paragraph(_escape(a), body_style)) for a in report.advantages],
                    bulletType="bullet",
                )
            )

        if report.disadvantages:
            elements.append(Paragraph("DISADVANTAGES", heading_style))
            elements.append(
                ListFlowable(
                    [ListItem(Paragraph(_escape(d), body_style)) for d in report.disadvantages],
                    bulletType="bullet",
                )
            )

        elements.append(Paragraph("RECOMMENDATION", heading_style))
        elements.append(Paragraph(_escape(report.recommendation), body_style))

        if report.source_references:
            elements.append(Paragraph("SOURCES", heading_style))
            for ref in report.source_references:
                num = ref.get("number", "?")
                title = _escape(str(ref.get("title", "Untitled")))
                url = str(ref.get("url", ""))
                elements.append(
                    Paragraph(f'{num}. <link href="{url}">{title}</link> — {_escape(url)}', link_style)
                )
                elements.append(Spacer(1, 3))

        doc.build(elements)
        return buffer.getvalue()