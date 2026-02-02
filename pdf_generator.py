"""
Production-Grade Page Interaction Capture Tool
PDF Report Generator - Create professional PDF reports
"""

import os
from datetime import datetime
from typing import List, Dict, Any, Optional

from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.units import inch
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_JUSTIFY
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.colors import HexColor
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, PageBreak,
    Image as RLImage, Table, TableStyle, KeepTogether
)
from reportlab.pdfgen import canvas
from PIL import Image as PILImage

from config import CaptureConfig


class NumberedCanvas(canvas.Canvas):
    """Custom canvas for page numbers"""
    
    def __init__(self, *args, **kwargs):
        canvas.Canvas.__init__(self, *args, **kwargs)
        self._saved_page_states = []

    def showPage(self):
        self._saved_page_states.append(dict(self.__dict__))
        self._startPage()

    def save(self):
        num_pages = len(self._saved_page_states)
        for state in self._saved_page_states:
            self.__dict__.update(state)
            self.draw_page_number(num_pages)
            canvas.Canvas.showPage(self)
        canvas.Canvas.save(self)

    def draw_page_number(self, page_count):
        self.setFont("Helvetica", 9)
        self.drawRightString(
            11 * inch, 0.5 * inch,
            f"Page {self._pageNumber} of {page_count}"
        )


class PDFReportGenerator:
    """Generate professional PDF reports from captured screenshots"""
    
    def __init__(self,
                 screenshots: List[Dict[str, Any]],
                 output_path: str,
                 url: str,
                 metadata: Dict[str, Any],
                 config: CaptureConfig):
        """
        Initialize PDF generator
        
        Args:
            screenshots: List of screenshot metadata
            output_path: Path for output PDF
            url: Target URL that was captured
            metadata: Capture metadata
            config: Configuration object
        """
        self.screenshots = screenshots
        self.output_path = output_path
        self.url = url
        self.metadata = metadata
        self.config = config
        
        # Create document
        self.doc = SimpleDocTemplate(
            output_path,
            pagesize=landscape(A4),
            rightMargin=30,
            leftMargin=30,
            topMargin=40,
            bottomMargin=40
        )
        
        # Setup styles
        self.styles = getSampleStyleSheet()
        self._setup_custom_styles()
        
        # Story elements
        self.story = []
    
    def _setup_custom_styles(self):
        """Create custom paragraph styles"""
        # Title style
        self.title_style = ParagraphStyle(
            'CustomTitle',
            parent=self.styles['Heading1'],
            fontSize=32,
            textColor=HexColor('#1a1a1a'),
            spaceAfter=20,
            alignment=TA_CENTER,
            fontName='Helvetica-Bold'
        )
        
        # Subtitle style
        self.subtitle_style = ParagraphStyle(
            'CustomSubtitle',
            parent=self.styles['Normal'],
            fontSize=12,
            textColor=HexColor('#666666'),
            spaceAfter=12,
            alignment=TA_CENTER,
            fontName='Helvetica'
        )
        
        # Section header style
        self.section_style = ParagraphStyle(
            'CustomSection',
            parent=self.styles['Heading2'],
            fontSize=18,
            textColor=HexColor('#2c3e50'),
            spaceAfter=12,
            spaceBefore=20,
            fontName='Helvetica-Bold'
        )
        
        # Interaction title style
        self.interaction_style = ParagraphStyle(
            'CustomInteraction',
            parent=self.styles['Heading3'],
            fontSize=14,
            textColor=HexColor('#34495e'),
            spaceAfter=8,
            fontName='Helvetica-Bold'
        )
        
        # Description style
        self.desc_style = ParagraphStyle(
            'CustomDescription',
            parent=self.styles['Normal'],
            fontSize=10,
            textColor=HexColor('#555555'),
            spaceAfter=12,
            fontName='Helvetica'
        )
        
        # Stats style
        self.stats_style = ParagraphStyle(
            'CustomStats',
            parent=self.styles['Normal'],
            fontSize=11,
            textColor=HexColor('#2c3e50'),
            spaceAfter=8,
            fontName='Helvetica',
            alignment=TA_LEFT
        )
    
    def _add_title_page(self):
        """Add title page to report"""
        # Main title
        self.story.append(Spacer(1, 1.5 * inch))
        self.story.append(Paragraph('Page Interaction Capture Report', self.title_style))
        
        self.story.append(Spacer(1, 0.5 * inch))
        
        # URL
        url_text = f'<b>Target URL:</b> {self.url}'
        self.story.append(Paragraph(url_text, self.subtitle_style))
        
        # Generation date
        gen_date = datetime.now().strftime("%B %d, %Y at %I:%M %p")
        date_text = f'<b>Generated:</b> {gen_date}'
        self.story.append(Paragraph(date_text, self.subtitle_style))
        
        self.story.append(Spacer(1, 0.3 * inch))
        
        # Statistics table
        stats = self.metadata.get('statistics', {})
        
        stats_data = [
            ['Metric', 'Value'],
            ['Total Interactions Discovered', str(stats.get('total_interactions_discovered', 0))],
            ['Total Interactions Processed', str(stats.get('total_interactions_processed', 0))],
            ['Total Screenshots Captured', str(stats.get('total_screenshots', 0))],
            ['Duplicates Skipped', str(stats.get('total_duplicates_skipped', 0))],
            ['Navigation Links Skipped', str(stats.get('total_navigation_skipped', 0))],
            ['Errors Encountered', str(stats.get('total_errors', 0))]
        ]
        
        stats_table = Table(stats_data, colWidths=[4 * inch, 2 * inch])
        stats_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), HexColor('#3498db')),
            ('TEXTCOLOR', (0, 0), (-1, 0), HexColor('#ffffff')),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 12),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), HexColor('#ecf0f1')),
            ('GRID', (0, 0), (-1, -1), 1, HexColor('#bdc3c7'))
        ]))
        
        self.story.append(stats_table)
        
        # Duration info
        if 'capture_info' in self.metadata:
            duration = self.metadata['capture_info'].get('duration_seconds', 0)
            if duration:
                duration_text = f'<b>Capture Duration:</b> {duration:.1f} seconds ({duration/60:.1f} minutes)'
                self.story.append(Spacer(1, 0.3 * inch))
                self.story.append(Paragraph(duration_text, self.subtitle_style))
        
        self.story.append(PageBreak())
    
    def _add_table_of_contents(self):
        """Add table of contents"""
        self.story.append(Paragraph('Table of Contents', self.section_style))
        self.story.append(Spacer(1, 0.2 * inch))
        
        # Group screenshots by context
        header_shots = [s for s in self.screenshots if s.get('context') == 'header']
        body_shots = [s for s in self.screenshots if s.get('context') == 'body']
        footer_shots = [s for s in self.screenshots if s.get('context') == 'footer']
        
        toc_items = []
        if header_shots:
            toc_items.append(f'Header Interactions: {len(header_shots)} screenshots')
        if body_shots:
            toc_items.append(f'Body Interactions: {len(body_shots)} screenshots')
        if footer_shots:
            toc_items.append(f'Footer Interactions: {len(footer_shots)} screenshots')
        
        for item in toc_items:
            self.story.append(Paragraph(f'• {item}', self.stats_style))
        
        self.story.append(PageBreak())
    
    def _add_screenshot_page(self, idx: int, screenshot: Dict[str, Any]):
        """
        Add a single screenshot page to the report
        
        Args:
            idx: Screenshot index (1-based)
            screenshot: Screenshot metadata
        """
        elements = []
        
        # Title with number
        title = f"{idx}. {screenshot['name']}"
        elements.append(Paragraph(title, self.interaction_style))
        
        # Description
        description = screenshot.get('description', '')
        if description:
            elements.append(Paragraph(description, self.desc_style))
        
        # Metadata
        context = screenshot.get('context', 'unknown')
        depth = screenshot.get('depth', 0)
        metadata_text = f'<i>Context: {context} | Depth: {depth}</i>'
        elements.append(Paragraph(metadata_text, self.desc_style))
        
        elements.append(Spacer(1, 0.15 * inch))
        
        # Add screenshot image
        try:
            filepath = screenshot['filepath']
            
            if os.path.exists(filepath):
                # Open image to get dimensions
                img = PILImage.open(filepath)
                img_width, img_height = img.size
                
                # Calculate scaling to fit in page
                # Landscape A4: 11.69 x 8.27 inches
                max_width = 10.5 * inch  # Leave margins
                max_height = 6.0 * inch  # Leave space for text
                
                aspect_ratio = img_height / float(img_width)
                
                # Scale to fit
                if img_width > max_width:
                    img_width = max_width
                    img_height = img_width * aspect_ratio
                
                if img_height > max_height:
                    img_height = max_height
                    img_width = img_height / aspect_ratio
                
                # Add image
                rl_image = RLImage(filepath, width=img_width, height=img_height)
                elements.append(rl_image)
            else:
                elements.append(Paragraph(
                    f'<i>Image not found: {filepath}</i>',
                    self.desc_style
                ))
                
        except Exception as e:
            error_text = f'<i>Error loading image: {str(e)}</i>'
            elements.append(Paragraph(error_text, self.desc_style))
        
        # Keep elements together on same page if possible
        self.story.append(KeepTogether(elements))
        self.story.append(PageBreak())
    
    def _add_error_summary(self):
        """Add error summary page if there were errors"""
        errors = self.metadata.get('errors', [])
        
        if not errors:
            return
        
        self.story.append(Paragraph('Error Summary', self.section_style))
        self.story.append(Spacer(1, 0.2 * inch))
        
        error_text = f'Total errors encountered: {len(errors)}'
        self.story.append(Paragraph(error_text, self.stats_style))
        self.story.append(Spacer(1, 0.2 * inch))
        
        # List first 10 errors
        for idx, error in enumerate(errors[:10]):
            error_type = error.get('type', 'unknown')
            error_msg = error.get('error', 'No message')
            element = error.get('element', 'Unknown element')
            
            error_details = f'<b>{idx + 1}. {error_type}</b><br/>'
            error_details += f'Element: {element}<br/>'
            error_details += f'Error: {error_msg}'
            
            self.story.append(Paragraph(error_details, self.desc_style))
            self.story.append(Spacer(1, 0.1 * inch))
        
        if len(errors) > 10:
            remaining = len(errors) - 10
            self.story.append(Paragraph(
                f'<i>... and {remaining} more errors (see JSON metadata for full list)</i>',
                self.desc_style
            ))
    
    def generate(self):
        """Generate the complete PDF report"""
        print("   📄 Generating PDF report...")
        
        if not self.screenshots:
            print("   ⚠️  No screenshots to include in report")
            return
        
        # Add title page
        self._add_title_page()
        
        # Add table of contents
        if len(self.screenshots) > 5:
            self._add_table_of_contents()
        
        # Add section headers and screenshots
        # Group by context
        contexts = ['header', 'body', 'footer']
        
        for context in contexts:
            context_screenshots = [
                s for s in self.screenshots 
                if s.get('context') == context
            ]
            
            if not context_screenshots:
                continue
            
            # Section header
            section_title = f'{context.title()} Interactions'
            self.story.append(Paragraph(section_title, self.section_style))
            self.story.append(Spacer(1, 0.2 * inch))
            
            # Add each screenshot
            for idx, screenshot in enumerate(context_screenshots, 1):
                print(f"   Adding screenshot {idx}/{len(context_screenshots)} from {context}")
                self._add_screenshot_page(idx, screenshot)
        
        # Add error summary if needed
        if self.metadata.get('errors'):
            self._add_error_summary()
        
        # Build PDF with custom page numbers
        try:
            self.doc.build(self.story, canvasmaker=NumberedCanvas)
            print(f"   ✓ PDF generated successfully: {self.output_path}")
        except Exception as e:
            print(f"   ❌ Error building PDF: {str(e)}")
            raise