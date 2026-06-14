"""
RiteOfWay PDF Generator.
Converts drafted content into correctly formatted Legal PDFs using ReportLab.
"""
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_JUSTIFY, TA_CENTER
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, PageBreak
from reportlab.lib.units import cm
from loguru import logger
import os

from riteofway.core.config import get_settings

class LegalDocumentPDF:
    def __init__(self):
        self.settings = get_settings()
        
        # Indian Legal formatting standards
        self.styles = getSampleStyleSheet()
        self.styles.add(ParagraphStyle(
            name='LegalNormal',
            fontName='Times-Roman',
            fontSize=12,
            leading=18, # 1.5 line spacing
            alignment=TA_JUSTIFY,
            spaceAfter=12
        ))
        self.styles.add(ParagraphStyle(
            name='LegalTitle',
            fontName='Times-Bold',
            fontSize=14,
            leading=20,
            alignment=TA_CENTER,
            spaceAfter=24
        ))
        self.styles.add(ParagraphStyle(
            name='Disclaimer',
            fontName='Times-Italic',
            fontSize=10,
            textColor='gray',
            alignment=TA_CENTER,
            spaceBefore=30
        ))

    def generate(self, title: str, body_html: str, output_path: str) -> str:
        """
        Generates a PDF using ReportLab with exact legal margins and fonts.
        Enforces the mandatory AI legal disclaimer.
        """
        logger.info(f"Generating PDF document: {output_path}")
        
        # Ensure dir exists
        os.makedirs(os.path.dirname(output_path), exist_ok=True)
        
        # Margins: 2.5cm all sides
        doc = SimpleDocTemplate(
            output_path,
            pagesize=A4,
            rightMargin=2.5*cm,
            leftMargin=2.5*cm,
            topMargin=2.5*cm,
            bottomMargin=2.5*cm
        )
        
        Story = []
        
        # 1. Title
        Story.append(Paragraph(title, self.styles['LegalTitle']))
        
        # 2. Body (In a real app, we parse HTML to ReportLab tags, 
        # for MVP we assume body_html is basic <p> tags stripped or converted)
        # Using simple replace for mock logic
        clean_body = body_html.replace('<b>', '<b>').replace('</b>', '</b>')
        paragraphs = clean_body.split('<p>')
        
        for p in paragraphs:
            clean_p = p.replace('</p>', '').strip()
            if clean_p:
                Story.append(Paragraph(clean_p, self.styles['LegalNormal']))
                
        # 3. CRITICAL: Mandatory AI Disclaimer
        Story.append(Spacer(1, 2*cm))
        Story.append(Paragraph(self.settings.LEGAL_DISCLAIMER.strip(), self.styles['Disclaimer']))
        
        doc.build(Story)
        logger.info(f"Successfully built PDF at {output_path}")
        
        return output_path
