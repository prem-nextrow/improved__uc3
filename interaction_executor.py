
import json
import time
import os
from pathlib import Path
from typing import Dict, List, Set, Optional, Any
from dataclasses import dataclass
from config import CaptureConfig
from playwright.sync_api import Page, Locator, TimeoutError as PlaywrightTimeoutError

@dataclass
class InteractionResult:
    """Result of a single interaction"""
    signature: str
    success: bool
    screenshot_path: Optional[str]
    error: Optional[str]
    depth: int
    interaction_type: str
    timestamp: float


class InteractionExecutor:
    """Executes interactions and captures screenshots based on discovered elements"""
    
    def __init__(self, page: Page, config: CaptureConfig, output_dir: str = "screenshots"):
        self.page = page
        self.config = config
        self.output_dir = Path(output_dir)
        self.processed_signatures: Set[str] = set()
        self.currently_open_menus: Set[str] = set()
        self.results: List[InteractionResult] = []
        self.signature_to_interaction: Dict[str, Dict] = {}
        
   
        self._setup_directories()
    
    def _setup_directories(self):
        """Create directory structure for screenshots"""
        self.output_dir.mkdir(parents=True, exist_ok=True)
        
        # Create depth-based subdirectories
        for depth in range(4):  # depth 0, 1, 2, 3
            (self.output_dir / f"depth{depth}").mkdir(exist_ok=True)
        
        print(f"📁 Created output directory: {self.output_dir}")
    
    def execute_interactions(self, elements_data: Dict) -> List[InteractionResult]:
        """
        Main execution flow - processes all interactions from JSON data
        
        Args:
            elements_data: The complete JSON data from JavaScript discovery
            
        Returns:
            List of interaction results
        """
        print("🚀 Starting interaction execution...")
        
        # Phase 1: Extract and validate interactions
        interactions = self._extract_safe_interactions(elements_data)
        print(f"✅ Found {len(interactions)} safe interactions to process")
        
        # Phase 2: Build lookup maps
        self._build_lookup_maps(interactions)
        
        # Phase 3: Group by depth
        depth_groups = self._group_by_depth(interactions)
        
        # Phase 4: Process in depth order
        for depth in sorted(depth_groups.keys()):
            print(f"\n{'='*60}")
            print(f"📊 Processing Depth {depth} ({len(depth_groups[depth])} interactions)")
            print(f"{'='*60}")
            
            for interaction in depth_groups[depth]:
                self._process_single_interaction(interaction)
        
        # Phase 5: Generate summary
        self._generate_summary()
        
        return self.results
    
    def _extract_safe_interactions(self, elements_data: Dict) -> List[Dict]:
     
        safe_interactions = []
        
        # Get interactions array
        interactions = elements_data.get('interactions', [])
        
        for interaction in interactions:
            if not interaction.get('isNavigation', False):
                safe_interactions.append(interaction)
            else:
                print(f"⚠️  Skipping navigation link: {interaction.get('elementId', {}).get('text', 'Unknown')}")
        
        return safe_interactions
    
    def _build_lookup_maps(self, interactions: List[Dict]):
        """Build signature -> interaction lookup map"""
        for interaction in interactions:
            signature = interaction['elementId']['signature']
            self.signature_to_interaction[signature] = interaction
        
        print(f"🗺️  Built lookup map with {len(self.signature_to_interaction)} entries")
    
    def _group_by_depth(self, interactions: List[Dict]) -> Dict[int, List[Dict]]:
        """
        Group interactions by depth level
        
        Returns:
            Dictionary mapping depth -> list of interactions
        """
        depth_groups = {}
        
        for interaction in interactions:
            depth = interaction.get('depth', 0)
            if depth not in depth_groups:
                depth_groups[depth] = []
            depth_groups[depth].append(interaction)
        
        # Print summary
        for depth, group in sorted(depth_groups.items()):
            print(f"  Depth {depth}: {len(group)} interactions")
        
        return depth_groups
    
    def _process_single_interaction(self, interaction: Dict):
        """
        Process a single interaction with full error handling
        
        Args:
            interaction: Interaction data from JSON
        """
        signature = interaction['elementId']['signature']
        text = interaction['elementId'].get('text', '')[:50]
        interaction_type = interaction.get('interactionType', 'click')
        depth = interaction.get('depth', 0)
        
        print(f"\n🎯 Processing: {text or signature[:50]}")
        print(f"   Type: {interaction_type}, Depth: {depth}")
        
        # Skip if already processed
        if signature in self.processed_signatures:
            print(f"   ⏭️  Already processed, skipping")
            return
        
        try:
            # Step 1: Ensure parent is open
            parent_signature = interaction.get('parentSignature')
            if parent_signature:
                self._ensure_parent_open(parent_signature)
            
            # Step 2: Find element (with fallback strategies)
            element = self._find_element(interaction)
            if not element:
                raise Exception("Element not found with any strategy")
            
            # Step 3: Scroll into view
            self._scroll_to_element(element)
            
            # Step 4: Perform interaction
            self._perform_interaction(element, interaction_type)
            
            # Step 5: Wait for effects
            time.sleep(self.config.INTERACTION_WAIT)
            
            # Step 6: Take screenshot
            screenshot_path = self._take_screenshot(interaction)
            
            # Step 7: Record success
            self.processed_signatures.add(signature)
            self.results.append(InteractionResult(
                signature=signature,
                success=True,
                screenshot_path=screenshot_path,
                error=None,
                depth=depth,
                interaction_type=interaction_type,
                timestamp=time.time()
            ))
            
            print(f"   ✅ Success! Screenshot: {screenshot_path}")
            
        except PlaywrightTimeoutError as e:
            error_msg = f"Timeout: {str(e)}"
            print(f"   ❌ {error_msg}")
            self._record_failure(signature, depth, interaction_type, error_msg)
            
        except Exception as e:
            error_msg = f"Error: {str(e)}"
            print(f"   ❌ {error_msg}")
            self._record_failure(signature, depth, interaction_type, error_msg)
    
    def _ensure_parent_open(self, parent_signature: str):
        """
        Ensure parent element is open/visible
        
        Args:
            parent_signature: Signature of parent element
        """
        # Check if already open
        if parent_signature in self.currently_open_menus:
            print(f"   👨‍👦 Parent already open")
            return
        
        # Get parent interaction
        parent = self.signature_to_interaction.get(parent_signature)
        if not parent:
            print(f"   ⚠️  Parent not found in lookup: {parent_signature[:50]}")
            return
        
        print(f"   👨‍👦 Opening parent: {parent['elementId'].get('text', '')[:30]}")
        
        try:
            # Find parent element
            parent_element = self._find_element(parent)
            if not parent_element:
                raise Exception("Parent element not found")
            
            # Check if already expanded (Option B from decision points)
            aria_expanded = parent_element.get_attribute('aria-expanded')
            if aria_expanded == 'true':
                print(f"   ✓ Parent already expanded")
                self.currently_open_menus.add(parent_signature)
                return
            
            # Scroll to parent
            self._scroll_to_element(parent_element)
            
            # Interact with parent
            parent_type = parent.get('interactionType', 'click')
            self._perform_interaction(parent_element, parent_type)
            
            # Wait for menu to open
            time.sleep(self.config.ANIMATION_WAIT)
            
            # Mark as open
            self.currently_open_menus.add(parent_signature)
            print(f"   ✓ Parent opened successfully")
            
        except Exception as e:
            print(f"   ⚠️  Failed to open parent: {e}")
    
    def _find_element(self, interaction: Dict) -> Optional[Locator]:
        el_id = interaction['elementId']
        tag = el_id.get('tag', '').lower()
        
        # Strategy 1: data-interaction-id (Set during discovery)
        index = el_id.get('index')
        if index is not None:
            locator = self.page.locator(f"[data-interaction-id='{index}']")
            if locator.count() > 0:
                print(f"   🔍 Found via index: {index}")
                return locator.first

        # Strategy 2: HTML ID (IDs are usually unique)
        html_id = el_id.get('id', '')
        if html_id:
            locator = self.page.locator(f"#{html_id}")
            if locator.count() > 0:
                print(f"   🔍 Found via ID: #{html_id}")
                return locator.first

        # Strategy 3: Specific Classes
        classes = el_id.get('classes', '').strip().replace(' ', '.')
        if classes:
            # We combine tag + classes for specificity, e.g., "button.cmp-button"
            locator = self.page.locator(f"{tag}.{classes}").first
            if locator.is_visible():
                print(f"   🔍 Found via Class: {tag}.{classes}")
                return locator

        # Strategy 4: Signature Path (The full CSS selector from JS)
        signature = el_id.get('signature', '')
        if signature:
            # Split the signature in case it contains the "|Text" part
            selector = signature.split('|')[0].strip()
            locator = self.page.locator(selector)
            if locator.count() > 0:
                print(f"   🔍 Found via Signature Selector")
                return locator.first

        # Strategy 5: Tag + Text fallback
        text = el_id.get('text', '').strip()
        if text and tag:
            # has-text is more resilient than :text() for elements with extra whitespace
            locator = self.page.locator(f"{tag}").get_by_text(text, exact=False)
            if locator.count() > 0:
                print(f"   🔍 Found via Tag + Text")
                return locator.first

        print(f"   ❌ All strategies failed for: {text or tag}")
        return None
    
    def _scroll_to_element(self, element: Locator):
        """Scroll element into view"""
        try:
            element.scroll_into_view_if_needed(timeout=self.config.ELEMENT_TIMEOUT)
            time.sleep(self.config.STABILITY_WAIT)
            print(f"   📜 Scrolled into view")
        except Exception as e:
            print(f"   ⚠️  Scroll failed: {e}")
    
    # def _perform_interaction(self, element: Locator, interaction_type: str):
    #     """
    #     Perform the actual interaction on element
        
    #     Args:
    #         element: Playwright locator
    #         interaction_type: Type of interaction (click, hover_then_click, etc.)
    #     """
    #     currenturl=self.page.url
    #     if interaction_type == "hover_then_click":
    #         print(f"   🖱️  Hovering then clicking...")
    #         element.hover(force=True)
    #         time.sleep(self.config.ANIMATION_WAIT)
    #         element.click(timeout=self.config.ELEMENT_TIMEOUT,force=True)
            
    #     elif interaction_type == "click":
    #         print(f"   🖱️  Clicking...")
    #         element.click(timeout=self.config.ELEMENT_TIMEOUT,force=True)
            
    #     elif interaction_type == "carousel_advance":
    #         print(f"   🎠 Advancing carousel...")
    #         element.click(timeout=self.config.ELEMENT_TIMEOUT)
    #         time.sleep(self.config.CAROUSEL_SLIDE_WAIT)
            
    #     else:
    #         # Default to click
    #         print(f"   🖱️  Clicking (default)...")
    #         element.click(timeout=self.config.ELEMENT_TIMEOUT)

    #     if currenturl!=self.page.url:
    #         print("redirecting to previous page")
    #         self.page.go_back(timeout=5000, wait_until="domcontentloaded")

    def _perform_interaction(self, element: Locator, interaction_type: str):
     """Perform interaction with JS event prevention"""
    
     current_url = self.page.url
    
    # Inject JavaScript to prevent navigation
     self.page.evaluate("""
        () => {
            // Prevent all navigation attempts
            window.addEventListener('beforeunload', (e) => {
                e.preventDefault();
                e.returnValue = '';
            }, { capture: true });
            
            // Stop all anchor clicks from navigating
            document.addEventListener('click', (e) => {
                if (e.target.tagName === 'A' || e.target.closest('a')) {
                    e.preventDefault();
                    e.stopPropagation();
                }
            }, { capture: true });
        }
    """)
    
     try:
        # Perform your interaction
        if interaction_type == "hover_then_click":
            element.hover(force=True)
            time.sleep(self.config.ANIMATION_WAIT)
            element.click(timeout=self.config.ELEMENT_TIMEOUT, force=True)
        elif interaction_type == "click":
            element.click(timeout=self.config.ELEMENT_TIMEOUT, force=True)
        elif interaction_type == "carousel_advance":
            element.click(timeout=self.config.ELEMENT_TIMEOUT)
            time.sleep(self.config.CAROUSEL_SLIDE_WAIT)
        else:
            element.click(timeout=self.config.ELEMENT_TIMEOUT)
            
        time.sleep(0.3)
        
     finally:
        # Remove event listeners (cleanup)
        self.page.evaluate("""
            () => {
                // Note: Can't easily remove anonymous listeners,
                // but they'll be gone after page reload anyway
            }
        """)
    
     if self.page.url != current_url:
        print(f"   ⚠️  Navigation occurred, going back")
        self.page.go_back(timeout=5000, wait_until="domcontentloaded")

    def _take_screenshot(self, interaction: Dict) -> str:
        """
        Take screenshot after interaction
        
        Args:
            interaction: Interaction data
            
        Returns:
            Screenshot file path
        """
        depth = interaction.get('depth', 0)
        text = interaction['elementId'].get('text', '').strip()
        index = interaction['elementId'].get('index', 0)
        
        # Generate filename
        filename = self._generate_screenshot_filename(depth, text, index)
        
        # Determine subdirectory
        subdir = self.output_dir / f"depth{depth}"
        filepath = subdir / filename
        
        # Wait before screenshot
        time.sleep(self.config.SCREENSHOT_WAIT)

        
        # Take screenshot
        self.page.screenshot(
            path=str(filepath),
            type=self.config.SCREENSHOT_FORMAT,
            full_page=self.config.FULL_PAGE_SCREENSHOTS
        )
        
        return str(filepath)
    
    def _generate_screenshot_filename(self, depth: int, text: str, index: int) -> str:
        """
        Generate meaningful screenshot filename
        
        Args:
            depth: Interaction depth
            text: Element text
            index: Element index
            
        Returns:
            Filename string
        """
        # Clean text for filename
        if text:
            # Remove special characters, limit length
            clean_text = "".join(c if c.isalnum() or c in (' ', '-', '_') else '' for c in text)
            clean_text = clean_text.strip().replace(' ', '_')[:40]
            filename = f"depth{depth}_{index:03d}_{clean_text}"
        else:
            filename = f"depth{depth}_{index:03d}_element"
        
        # Add extension
        ext = self.config.SCREENSHOT_FORMAT
        return f"{filename}.{ext}"
    
    def _record_failure(self, signature: str, depth: int, interaction_type: str, error: str):
        """Record failed interaction"""
        self.results.append(InteractionResult(
            signature=signature,
            success=False,
            screenshot_path=None,
            error=error,
            depth=depth,
            interaction_type=interaction_type,
            timestamp=time.time()
        ))
    
    def _generate_summary(self):
        """Generate and save execution summary"""
        print(f"\n{'='*60}")
        print("📊 EXECUTION SUMMARY")
        print(f"{'='*60}")
        
        total = len(self.results)
        successful = sum(1 for r in self.results if r.success)
        failed = total - successful
        
        print(f"Total interactions processed: {total}")
        print(f"✅ Successful: {successful}")
        print(f"❌ Failed: {failed}")
        
        if failed > 0:
            print(f"\n⚠️  Failed interactions:")
            for result in self.results:
                if not result.success:
                    print(f"  - {result.signature[:50]}: {result.error}")
        
        # Group by depth
        depth_stats = {}
        for result in self.results:
            depth = result.depth
            if depth not in depth_stats:
                depth_stats[depth] = {'success': 0, 'failed': 0}
            if result.success:
                depth_stats[depth]['success'] += 1
            else:
                depth_stats[depth]['failed'] += 1
        
        print(f"\n📊 By Depth:")
        for depth in sorted(depth_stats.keys()):
            stats = depth_stats[depth]
            print(f"  Depth {depth}: {stats['success']} success, {stats['failed']} failed")
        
        # Save summary to JSON
        summary_path = self.output_dir / "execution_summary.json"
        with open(summary_path, 'w') as f:
            json.dump({
                'total': total,
                'successful': successful,
                'failed': failed,
                'by_depth': depth_stats,
                'results': [
                    {
                        'signature': r.signature,
                        'success': r.success,
                        'screenshot': r.screenshot_path,
                        'error': r.error,
                        'depth': r.depth,
                        'type': r.interaction_type,
                        'timestamp': r.timestamp
                    }
                    for r in self.results
                ]
            }, f, indent=2)
        
        print(f"\n💾 Summary saved to: {summary_path}")


def execute_from_json(page: Page, elements_data: Dict, config: CaptureConfig = None, 
                     output_dir: str = "screenshots") -> List[InteractionResult]:
    if config is None:
        config = CaptureConfig()
    
    executor = InteractionExecutor(page, config, output_dir)
    return executor.execute_interactions(elements_data)