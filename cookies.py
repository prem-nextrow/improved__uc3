import re
import time


def click_cookie_button_smart(page, max_wait_time=10000):
    patterns = [
        re.compile(r'accept\s*all', re.IGNORECASE),
        re.compile(r'accept\s*cookies?', re.IGNORECASE),
        re.compile(r'accept\s*everything', re.IGNORECASE),
        re.compile(r'accept\s*and\s*close', re.IGNORECASE),
        re.compile(r'accept\s*and\s*continue', re.IGNORECASE),
        re.compile(r'accept\s*&\s*continue', re.IGNORECASE),
        re.compile(r'accept\s*terms?', re.IGNORECASE),
        re.compile(r'accept\s*privacy', re.IGNORECASE),
        re.compile(r'i\s*accept', re.IGNORECASE),
        re.compile(r'^accept$', re.IGNORECASE),
        re.compile(r'yes,?\s*i.*accept', re.IGNORECASE),
        
        re.compile(r'allow\s*all', re.IGNORECASE),
        re.compile(r'allow\s*cookies?', re.IGNORECASE),
        re.compile(r'allow\s*everything', re.IGNORECASE),
        re.compile(r'allow\s*selection', re.IGNORECASE),
        re.compile(r'^allow$', re.IGNORECASE),
        

        re.compile(r'agree\s*all', re.IGNORECASE),
        re.compile(r'agree\s*and\s*continue', re.IGNORECASE),
        re.compile(r'agree\s*&\s*continue', re.IGNORECASE),
        re.compile(r'agree\s*and\s*close', re.IGNORECASE),
        re.compile(r'agree\s*to\s*all', re.IGNORECASE),
        re.compile(r'i\s*agree', re.IGNORECASE),
        re.compile(r'^agree$', re.IGNORECASE),
        
        re.compile(r'consent', re.IGNORECASE),
        re.compile(r'give\s*consent', re.IGNORECASE),
        re.compile(r'i\s*consent', re.IGNORECASE),
        
        re.compile(r'confirm\s*all', re.IGNORECASE),
        re.compile(r'confirm\s*choices?', re.IGNORECASE),
        re.compile(r'confirm\s*selection', re.IGNORECASE),
        re.compile(r'^confirm$', re.IGNORECASE),
        
        re.compile(r'continue\s*to\s*site', re.IGNORECASE),
        re.compile(r'continue\s*without', re.IGNORECASE),
        re.compile(r'^continue$', re.IGNORECASE),
    
        re.compile(r'proceed', re.IGNORECASE),
        re.compile(r'^ok$', re.IGNORECASE),
        re.compile(r'^okay$', re.IGNORECASE),
        re.compile(r'got\s*it', re.IGNORECASE),
        re.compile(r'understood', re.IGNORECASE),
        re.compile(r'i\s*understand', re.IGNORECASE),
        
        # Yes variations
        re.compile(r'^yes$', re.IGNORECASE),
        re.compile(r'yes,?\s*i\s*accept', re.IGNORECASE),
        re.compile(r'yes,?\s*accept', re.IGNORECASE),
        re.compile(r'yes,?\s*agree', re.IGNORECASE),
        
        # That's ok/fine variations
        re.compile(r'that.*ok', re.IGNORECASE),
        re.compile(r'that.*fine', re.IGNORECASE),
        re.compile(r'sounds?\s*good', re.IGNORECASE),
        
        # Dismiss variations
        re.compile(r'dismiss', re.IGNORECASE),
        
        # Save variations (for cookie preferences)
        re.compile(r'save\s*and\s*close', re.IGNORECASE),
        re.compile(r'save\s*preferences', re.IGNORECASE),
        re.compile(r'save\s*settings?', re.IGNORECASE),
        re.compile(r'save\s*choices?', re.IGNORECASE),
        
        # Enable variations
        re.compile(r'enable\s*all', re.IGNORECASE),
        
        # Common multi-language patterns (English variations)
        re.compile(r'accept.*necessary', re.IGNORECASE),
        re.compile(r'essential.*only', re.IGNORECASE),
        
        # Short single words that might be buttons
        re.compile(r'^done$', re.IGNORECASE),
        re.compile(r'^close$', re.IGNORECASE),
    ]
    
    start_time = time.time()
    
    while (time.time() - start_time) * 1000 < max_wait_time:
        
        # Strategy 1: Check all buttons using get_by_role
        try:
            buttons = page.get_by_role('button').all()
            
            for button in buttons:
                try:
                    if not button.is_visible():
                        continue
                    
                    text = None
                    try:
                        text = button.inner_text(timeout=1000).strip()
                    except:
                        try:
                            text = button.text_content(timeout=1000)
                            if text:
                                text = text.strip()
                        except:
                            pass
                    
                    if not text:
                        continue
                    
                    for pattern in patterns:
                        if pattern.search(text):
                            print(f" Found matching button: '{text}'")
                            button.click(timeout=2000)
                            print(f" Successfully clicked button: '{text}'")
                            return True
                except Exception as e:
                    continue
        except:
            pass
        
        try:
            # Check regular anchor tags
            anchors = page.locator('a').all()
            
            for anchor in anchors:
                try:
                    if not anchor.is_visible():
                        continue
                    
                    text = None
                    try:
                        text = anchor.inner_text(timeout=1000).strip()
                    except:
                        try:
                            text = anchor.text_content(timeout=1000)
                            if text:
                                text = text.strip()
                        except:
                            pass
                    
                    if not text:
                        continue
                    
                    for pattern in patterns:
                        if pattern.search(text):
                            print(f"✓ Found matching anchor: '{text}'")
                            anchor.click(timeout=2000)
                            print(f"✓ Successfully clicked anchor: '{text}'")
                            return True
                except Exception as e:
                    continue
        except:
            pass
        
        # Strategy 3: Check divs with role="button" or onclick
        try:
            clickable_divs = page.locator('div[role="button"], div[onclick], div[class*="button"], div[class*="btn"]').all()
            
            for div in clickable_divs:
                try:
                    if not div.is_visible():
                        continue
                    
                    text = None
                    try:
                        text = div.inner_text(timeout=1000).strip()
                    except:
                        try:
                            text = div.text_content(timeout=1000)
                            if text:
                                text = text.strip()
                        except:
                            pass
                    
                    if not text:
                        continue
                    
                    for pattern in patterns:
                        if pattern.search(text):
                            print(f"✓ Found matching div: '{text}'")
                            div.click(timeout=2000)
                            print(f"✓ Successfully clicked div: '{text}'")
                            return True
                except Exception as e:
                    continue
        except:
            pass
        

        for frame in page.frames:
            if "sourcepoint" in frame.url or "trustarc" in frame.url:
                try:
                    frame.get_by_role(
                        "button",
                         name=re.compile("accept", re.I)
                ).click(timeout=3000)
                except:
                    pass


        
        try:
            clickable_spans = page.locator('span[role="button"], span[onclick], span[class*="button"], span[class*="btn"]').all()
            
            for span in clickable_spans:
                try:
                    if not span.is_visible():
                        continue
                    
                    text = None
                    try:
                        text = span.inner_text(timeout=1000).strip()
                    except:
                        try:
                            text = span.text_content(timeout=1000)
                            if text:
                                text = text.strip()
                        except:
                            pass
                    
                    if not text:
                        continue
                    
                    for pattern in patterns:
                        if pattern.search(text):
                            print(f"✓ Found matching span: '{text}'")
                            span.click(timeout=2000)
                            print(f"✓ Successfully clicked span: '{text}'")
                            return True
                except Exception as e:
                    continue
        except:
            pass
        
       
        try:
            clickable_elements = page.locator('[tabindex]:not([tabindex="-1"])').all()
            
            for element in clickable_elements:
                try:
                    if not element.is_visible():
                        continue
                    
                    text = None
                    try:
                        text = element.inner_text(timeout=1000).strip()
                    except:
                        try:
                            text = element.text_content(timeout=1000)
                            if text:
                                text = text.strip()
                        except:
                            pass
                    
                    if not text:
                        continue
                    
                    for pattern in patterns:
                        if pattern.search(text):
                            print(f" Found matching clickable element: '{text}'")
                            element.click(timeout=2000)
                            print(f" Successfully clicked element: '{text}'")
                            return True
                except Exception as e:
                    continue
        except:
            pass
        
 
        try:
           
            pointer_elements = page.locator('[style*="cursor: pointer"], [style*="cursor:pointer"]').all()
            
            for element in pointer_elements:
                try:
                    if not element.is_visible():
                        continue
                    
                    text = None
                    try:
                        text = element.inner_text(timeout=1000).strip()
                    except:
                        try:
                            text = element.text_content(timeout=1000)
                            if text:
                                text = text.strip()
                        except:
                            pass
                    
                    if not text:
                        continue
                    
                    for pattern in patterns:
                        if pattern.search(text):
                            print(f" Found matching pointer element: '{text}'")
                            element.click(timeout=2000)
                            print(f" Successfully clicked pointer element: '{text}'")
                            return True
                except Exception as e:
                    continue
        except:
            pass
        
        page.wait_for_timeout(500)
    
    print(" No matching cookie button found")
    return False


def close_modals(page, max_attempts=3):
  
    closed_count = 0
    
    for attempt in range(max_attempts):
        modal_closed = False
        
      
        close_button_names = [
            'Close', 'close', 'CLOSE',
            'X', '×', '✕', '✖', '⨉',
            'Dismiss', 'dismiss', 'DISMISS',
            'Cancel', 'cancel', 'CANCEL',
            'No thanks', 'No Thanks', 'NO THANKS',
            'Maybe later', 'Maybe Later',
            'Not now', 'Not Now', 'NOT NOW',
            'Skip', 'skip', 'SKIP',
            'Hide', 'hide',
            'Got it', 'GOT IT',
            'I understand',
            'Continue without',
            'Decline', 'decline',
            'Reject', 'reject',
            'Reject all', 'Reject All',
            'No', 'no', 'NO'
        ]
        
        for name in close_button_names:
            try:
                close_btn = page.get_by_role('button', name=name)
                if close_btn.count() > 0:
                    visible_buttons = [btn for btn in close_btn.all() if btn.is_visible()]
                    if visible_buttons:
                        visible_buttons[0].click(timeout=2000)
                        print(f"✓ Closed modal using button: '{name}'")
                        modal_closed = True
                        closed_count += 1
                        page.wait_for_timeout(1000)
                        break
            except:
                pass
        
        if modal_closed:
            continue
        
        # Strategy 2: Search all clickable elements (buttons, a, div, span) for close text
        close_text_patterns = [
            re.compile(r'^[×✕✖⨉xX]$'),
            re.compile(r'^close$', re.IGNORECASE),
            re.compile(r'^dismiss$', re.IGNORECASE),
            re.compile(r'^cancel$', re.IGNORECASE),
            re.compile(r'^no\s*thanks?$', re.IGNORECASE),
            re.compile(r'^skip$', re.IGNORECASE),
            re.compile(r'^decline$', re.IGNORECASE),
            re.compile(r'^reject$', re.IGNORECASE),
        ]
        
        # Check buttons, anchors, divs, and spans
        element_types = [
            'button',
            'a',
            'div[role="button"]',
            'div[onclick]',
            'div[class*="close"]',
            'div[class*="dismiss"]',
            'span[role="button"]',
            'span[onclick]',
            'span[class*="close"]',
            'span[class*="dismiss"]',
            'i[class*="close"]',
            'svg[class*="close"]'
        ]
        
        for elem_type in element_types:
            try:
                elements = page.locator(elem_type).all()
                
                for element in elements:
                    try:
                        if not element.is_visible():
                            continue
                        
                        text = None
                        try:
                            text = element.inner_text(timeout=500).strip()
                        except:
                            try:
                                text = element.text_content(timeout=500)
                                if text:
                                    text = text.strip()
                            except:
                                pass
                        
                        if text:
                            for pattern in close_text_patterns:
                                if pattern.search(text):
                                    element.click(timeout=2000)
                                    print(f"✓ Closed modal using {elem_type}: '{text}'")
                                    modal_closed = True
                                    closed_count += 1
                                    page.wait_for_timeout(1000)
                                    break
                        
                        if modal_closed:
                            break
                    except:
                        continue
                
                if modal_closed:
                    break
            except:
                continue
        
        if modal_closed:
            continue
        
        
        close_selectors = [
            # ID selectors
            '#close-pc-btn-handler',
            '#close-modal',
            '#closeModal',
            '#modal-close',
            '#close-button',
            '#closeButton',
            '#close',
            '#dismiss',
            '#btn-close',
            '#modalClose',
            
            # Class selectors for buttons
            'button.modal-close',
            'button.close-modal',
            'button.close-button',
            'button.closeButton',
            'button.btn-close',
            'button.close',
            'button.dismiss',
            
            # Class selectors for any element
            '.modal-close',
            '.close-modal',
            '.close-button',
            '.closeButton',
            '.btn-close',
            '.close',
            '.dismiss',
            '.close-icon',
            '.modal-close-btn',
            '.popup-close',
            '.dialog-close',
            '.overlay-close',
            '.lightbox-close',
            
            # Anchor tags
            'a.modal-close',
            'a.close',
            'a[class*="close"]',
            
            # Divs
            'div.modal-close',
            'div.close',
            'div[class*="close"][role="button"]',
            'div[class*="close"][onclick]',
            
            # Spans
            'span.modal-close',
            'span.close',
            'span[class*="close"][role="button"]',
            
            # Aria-label selectors
            '[aria-label="Close"]',
            '[aria-label="close"]',
            '[aria-label="Close dialog"]',
            '[aria-label="Close modal"]',
            '[aria-label="Dismiss"]',
            '[aria-label="dismiss"]',
            '[aria-label*="close" i]',
            '[aria-label*="dismiss" i]',
            
            # Button class patterns
            'button[class*="close"]',
            'button[class*="Close"]',
            'button[class*="dismiss"]',
            'button[class*="Dismiss"]',
            
            # Data attribute selectors
            '[data-dismiss="modal"]',
            '[data-close="modal"]',
            '[data-close]',
            '[data-dismiss]',
            '[data-modal-close]',
            '[data-testid*="close"]',
            '[data-testid*="dismiss"]',
            
            # Title attribute selectors
            '[title="Close"]',
            '[title="close"]',
            '[title*="Close" i]',
            '[title="Dismiss"]',
            
            # SVG and icon selectors
            'svg[class*="close"]',
            'svg[aria-label*="close" i]',
            'i[class*="close"]',
            'i[class*="times"]',
            'i.fa-times',
            'i.fa-close',
            
            # Generic overlay/backdrop (clickable to close)
            '.modal-backdrop',
            '.overlay',
            '.popup-overlay',
            '[class*="backdrop"]',
            
            # Cookie banner specific
            '.cookie-banner-close',
            '#cookie-close',
            '[data-cookie-close]',
            
            # Newsletter/popup specific
            '.newsletter-close',
            '.popup-close-btn',
            
   
            '.MuiDialog-close',  # Material-UI
            '.ant-modal-close',  # Ant Design
            '.modal-header .close',  # Bootstrap
        ]
        
        for selector in close_selectors:
            try:
                elements = page.locator(selector).all()
                for elem in elements:
                    if elem.is_visible():
                        elem.click(timeout=2000)
                        print(f"✓ Closed modal using selector: {selector}")
                        modal_closed = True
                        closed_count += 1
                        page.wait_for_timeout(1000)
                        break
                if modal_closed:
                    break
            except:
                continue
        
        if modal_closed:
            continue
        
        try:
            page.keyboard.press('Escape')
            page.wait_for_timeout(500)
            print(f" Pressed Escape key to close modal")
            modal_closed = True
            closed_count += 1
        except:
            pass
        
        if not modal_closed:
            break
    
    if closed_count > 0:
        print(f" Closed {closed_count} modal(s)")
    else:
        print("ℹ No modals to close")
    
    return closed_count > 0


def take_screenshot(page, filepath='screenshot.jpeg', full_page=True, quality=90):
 
    try:
        page.screenshot(
            full_page=full_page,
            path=filepath,
            type='jpeg',
            quality=quality
        )
        print(f" Screenshot saved: {filepath}")
        return True
    except Exception as e:
        print(f" Failed to take screenshot: {e}")
        return False