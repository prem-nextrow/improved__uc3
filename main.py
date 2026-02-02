#!/usr/bin/env python3
"""
Production-Grade Page Interaction Capture Tool
Main CLI Interface

Usage:
    python main.py <url> [options]
    
Example:
    python main.py https://example.com
    python main.py https://example.com --output ./my_screenshots --pdf ./report.pdf
    python main.py https://example.com --max-depth 4 --verbosity detailed
"""

import sys
import os
import argparse
from typing import Optional

from config import CaptureConfig
from capture_engine import InteractionCapture


def parse_arguments():
    """Parse command line arguments"""
    parser = argparse.ArgumentParser(
        description='Production-Grade Page Interaction Capture Tool',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog='''
Examples:
  %(prog)s https://example.com
  %(prog)s https://example.com --output ./screenshots --pdf ./report.pdf
  %(prog)s https://example.com --max-depth 4 --verbosity detailed
  %(prog)s https://example.com --no-pdf --organize
  %(prog)s https://example.com --headless false --max-interactions 500

For more information, visit: https://github.com/yourusername/interaction-capture
        '''
    )
    
    # Required arguments
    parser.add_argument(
        'url',
        type=str,
        help='Target URL to capture (include http:// or https://)'
    )
    
    # Output options
    output_group = parser.add_argument_group('Output Options')
    output_group.add_argument(
        '--output', '-o',
        type=str,
        default='./screenshots',
        help='Output directory for screenshots (default: ./screenshots)'
    )
    output_group.add_argument(
        '--pdf', '-p',
        type=str,
        default='./interaction_report.pdf',
        help='Path for PDF report (default: ./interaction_report.pdf)'
    )
    output_group.add_argument(
        '--no-pdf',
        action='store_true',
        help='Skip PDF generation'
    )
    output_group.add_argument(
        '--organize',
        action='store_true',
        help='Organize screenshots by type (header/body/footer)'
    )
    
    # Capture options
    capture_group = parser.add_argument_group('Capture Options')
    capture_group.add_argument(
        '--max-depth',
        type=int,
        default=3,
        help='Maximum depth for nested interactions (default: 3)'
    )
    capture_group.add_argument(
        '--max-interactions',
        type=int,
        default=1000,
        help='Maximum total interactions to process (default: 1000)'
    )
    capture_group.add_argument(
        '--max-breadth',
        type=int,
        default=20,
        help='Maximum elements per depth level (default: 20)'
    )
    capture_group.add_argument(
        '--max-carousel-slides',
        type=int,
        default=15,
        help='Maximum slides per carousel (default: 15)'
    )
    
    # Browser options
    browser_group = parser.add_argument_group('Browser Options')
    browser_group.add_argument(
        '--headless',
        type=str,
        choices=['true', 'false'],
        default='true',
        help='Run browser in headless mode (default: true)'
    )
    browser_group.add_argument(
        '--viewport-width',
        type=int,
        default=1920,
        help='Browser viewport width (default: 1920)'
    )
    browser_group.add_argument(
        '--viewport-height',
        type=int,
        default=1080,
        help='Browser viewport height (default: 1080)'
    )
    
    # Timing options
    timing_group = parser.add_argument_group('Timing Options')
    timing_group.add_argument(
        '--interaction-wait',
        type=float,
        default=1.5,
        help='Wait time after interactions in seconds (default: 1.5)'
    )
    timing_group.add_argument(
        '--scroll-wait',
        type=float,
        default=0.5,
        help='Wait time after scrolling in seconds (default: 0.5)'
    )
    
    # Filtering options
    filter_group = parser.add_argument_group('Filtering Options')
    filter_group.add_argument(
        '--skip-external',
        action='store_true',
        help='Skip external links (enabled by default)'
    )
    filter_group.add_argument(
        '--skip-downloads',
        action='store_true',
        help='Skip file downloads (enabled by default)'
    )
    
    # Advanced options
    advanced_group = parser.add_argument_group('Advanced Options')
    advanced_group.add_argument(
        '--verbosity', '-v',
        type=str,
        choices=['minimal', 'normal', 'detailed', 'debug'],
        default='normal',
        help='Logging verbosity (default: normal)'
    )
    advanced_group.add_argument(
        '--max-time',
        type=int,
        default=3600,
        help='Maximum execution time in seconds (default: 3600, 0=unlimited)'
    )
    advanced_group.add_argument(
        '--max-memory',
        type=int,
        default=2048,
        help='Maximum memory usage in MB (default: 2048, 0=unlimited)'
    )
    advanced_group.add_argument(
        '--no-popups',
        action='store_true',
        help='Disable automatic popup dismissal'
    )
    
    return parser.parse_args()


def validate_url(url: str) -> str:
    """
    Validate and normalize URL
    
    Args:
        url: Input URL
        
    Returns:
        Normalized URL
    """
    url = url.strip()
    
    # Add protocol if missing
    if not url.startswith(('http://', 'https://')):
        url = 'https://' + url
    
    return url


def create_config_from_args(args) -> CaptureConfig:
    """
    Create CaptureConfig from command line arguments
    
    Args:
        args: Parsed command line arguments
        
    Returns:
        CaptureConfig instance
    """
    config = CaptureConfig()
    
    # Output options
    config.GENERATE_PDF = not args.no_pdf
    config.ORGANIZE_BY_TYPE = args.organize
    
    # Capture options
    config.MAX_DEPTH = args.max_depth
    config.MAX_INTERACTIONS = args.max_interactions
    config.MAX_BREADTH = args.max_breadth
    config.MAX_CAROUSEL_SLIDES = args.max_carousel_slides
    
    # Browser options
    config.HEADLESS = args.headless == 'true'
    config.VIEWPORT_WIDTH = args.viewport_width
    config.VIEWPORT_HEIGHT = args.viewport_height
    
    # Timing options
    config.INTERACTION_WAIT = args.interaction_wait
    config.SCROLL_WAIT = args.scroll_wait
    
    # Advanced options
    config.VERBOSITY = args.verbosity
    config.MAX_EXECUTION_TIME = args.max_time
    config.MAX_MEMORY_MB = args.max_memory
    config.AUTO_DISMISS_POPUPS = not args.no_popups
    
    return config


def print_banner():
    """Print application banner"""
    banner = """
╔══════════════════════════════════════════════════════════════════════╗
║                                                                      ║
║        Production-Grade Page Interaction Capture Tool                ║
║                                                                      ║
║        Captures ALL interactive elements on web pages                ║
║        • Menus & Dropdowns  • Accordions & Tabs                      ║
║        • Carousels & Sliders • Modals & Overlays                     ║
║        • Nested Interactions • Smart Deduplication                   ║
║                                                                      ║
╚══════════════════════════════════════════════════════════════════════╝
    """
    print(banner)


def print_config_summary(url: str, output_dir: str, pdf_path: str, config: CaptureConfig):
    """Print configuration summary"""
    print("\n📋 Configuration Summary:")
    print(f"   URL: {url}")
    print(f"   Output Directory: {output_dir}")
    if config.GENERATE_PDF:
        print(f"   PDF Report: {pdf_path}")
    print(f"   Max Depth: {config.MAX_DEPTH}")
    print(f"   Max Interactions: {config.MAX_INTERACTIONS}")
    print(f"   Verbosity: {config.VERBOSITY}")
    print(f"   Headless: {config.HEADLESS}")
    print()


def main():
    """Main entry point"""
    try:
        # Print banner
        print_banner()
        
        # Check if URL provided
        if len(sys.argv) < 2:
            print("❌ Error: URL required\n")
            print("Usage: python main.py <url> [options]")
            print("Example: python main.py https://example.com")
            print("\nFor more options, run: python main.py --help")
            sys.exit(1)
        
        # Parse arguments
        args = parse_arguments()
        
        # Validate URL
        url = validate_url(args.url)
        
        # Create configuration
        config = create_config_from_args(args)
        
        # Print configuration
        print_config_summary(url, args.output, args.pdf, config)
        
        # Create capture engine
        print("🚀 Initializing capture engine...")
        capture = InteractionCapture(
            url=url,
            output_dir=args.output,
            pdf_path=args.pdf,
            config=config
        )
        
        # Run capture
        success = capture.run()
        
        if success:
            print("\n✅ Capture completed successfully!")
            print(f"\n📁 Results:")
            print(f"   Screenshots: {args.output}/")
            if config.GENERATE_PDF:
                print(f"   PDF Report: {args.pdf}")
            print(f"   Metadata: {os.path.join(args.output, 'capture_metadata.json')}")
            sys.exit(0)
        else:
            print("\n❌ Capture failed!")
            sys.exit(1)
            
    except KeyboardInterrupt:
        print("\n\n⚠️  Capture interrupted by user")
        sys.exit(130)
        
    except Exception as e:
        print(f"\n❌ Fatal error: {str(e)}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()