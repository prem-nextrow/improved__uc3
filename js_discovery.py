"""
Production-Grade Page Interaction Capture Tool
JavaScript Discovery Engine - Browser-side element discovery
"""
from config import CaptureConfig
import json
class JavaScriptDiscovery:
    """JavaScript code for discovering interactive elements in the browser"""
    
   
    
    @staticmethod
    def get_complete_discovery_script() -> str:

        config  = CaptureConfig()
        """
        This script:
        1. Finds ALL potentially interactive elements (even hidden)
        2. Temporarily opens/hovers each to reveal nested content
        3. Discovers what appears
        4. Builds complete interaction tree
        5. Filters navigation at the end
        """
        return """
        (() => {
            const config = """ + json.dumps(config.to_dict()) + """;
            const baseDomain = window.location.hostname;
            const allInteractions = new Map();  // Use Map for deduplication
            let elementIndex = 0;
            
            // ==================== HELPER FUNCTIONS ====================
            
            function getElementSignature(el) {
                // Create unique signature for element
                try {
                    const rect = el.getBoundingClientRect();
                    const path = getElementPath(el);
                    return path + '|' + (el.textContent || '').trim().substring(0, 50);
                } catch {
                    return Math.random().toString();
                }
            }
            
            function getElementPath(el) {
                // Get unique path to element (like CSS selector but more stable)
                const path = [];
                let current = el;
                
                while (current && current !== document.body) {
                    let selector = current.tagName.toLowerCase();
                    
                    if (current.id) {
                        selector += '#' + current.id;
                        path.unshift(selector);
                        break;  // ID is unique enough
                    }
                    
                    if (current.className) {
                        const classes = Array.from(current.classList).slice(0, 2).join('.');
                        if (classes) selector += '.' + classes;
                    }
                    
                    // Add index among siblings
                    const siblings = Array.from(current.parentNode?.children || []);
                    const index = siblings.indexOf(current);
                    if (index > 0) selector += `:nth-child(${index + 1})`;
                    
                    path.unshift(selector);
                    current = current.parentNode;
                }
                
                return path.join(' > ');
            }
            
            function isInteractive(el) {
                // Check if element COULD be interactive (even if hidden)
                const tag = el.tagName;
                
                // Always interactive tags
                if (['A', 'BUTTON', 'INPUT', 'SELECT', 'TEXTAREA'].includes(tag)) {
                    return true;
                }
                
                // Has interactive attributes?
                const interactiveAttrs = [
                    'onclick', 'onmousedown', 'onmouseup',
                    'data-toggle', 'data-target', 'data-bs-toggle', 'data-bs-target',
                    'aria-expanded', 'aria-haspopup', 'aria-controls',
                    'role'
                ];
                
                if (interactiveAttrs.some(attr => el.hasAttribute(attr))) {
                    return true;
                }
                
                // Has interactive role?
                const role = el.getAttribute('role');
                if (role && ['button', 'tab', 'menuitem', 'link', 'switch', 'checkbox'].includes(role)) {
                    return true;
                }
                
                // Has cursor pointer?
                const style = window.getComputedStyle(el);
                if (style.cursor === 'pointer') {
                    return true;
                }
                
                // Has event listeners? (We can't detect all, but try)
                if (el.onclick) {
                    return true;
                }
                
                return false;
            }
            
            function isCurrentlyVisible(el) {
                // Check if element is visible RIGHT NOW
                try {
                    const style = window.getComputedStyle(el);
                    const rect = el.getBoundingClientRect();
                    
                    return style.display !== 'none' &&
                           style.visibility !== 'hidden' &&
                           parseFloat(style.opacity) > 0.01 &&
                           rect.width > 1 &&
                           rect.height > 1;
                } catch {
                    return false;
                }
            }
            
            function canRevealContent(el) {
                // Check if this element might reveal hidden content when interacted with
                
                // Has aria-expanded="false"
                if (el.getAttribute('aria-expanded') === 'false') {
                    return true;
                }
                
                // Has data-toggle
                if (el.hasAttribute('data-toggle') || el.hasAttribute('data-bs-toggle')) {
                    return true;
                }
                
                // Is a closed details/summary
                if (el.tagName === 'SUMMARY') {
                    const details = el.closest('details');
                    if (details && !details.hasAttribute('open')) {
                        return true;
                    }
                }
                
                // In a menu/navigation context
                if (el.closest('nav') || el.closest('[role="menu"]') || 
                    el.closest('.menu') || el.closest('.dropdown')) {
                    return true;
                }
                
                // Has classes suggesting it reveals content
                const classes = el.className.toLowerCase();
                if (classes.includes('dropdown') || 
                    classes.includes('accordion') ||
                    classes.includes('toggle') ||
                    classes.includes('expand')) {
                    return true;
                }
                
                return false;
            }
            
            function getUrlCategory(url) {
                if (!url || url === '' || url === '/') return 'empty';
                
                const urlLower = url.toLowerCase().trim();
                
                if (urlLower.startsWith('#')) return 'anchor';
                if (urlLower.startsWith('javascript:')) return 'javascript';
                
                const specialProtocols = ['mailto:', 'tel:', 'sms:', 'fax:', 'callto:'];
                if (specialProtocols.some(p => urlLower.startsWith(p))) {
                    return 'special_protocol';
                }
                
                const fileExtensions = config.SKIP_FILE_EXTENSIONS || [];
                if (fileExtensions.some(ext => urlLower.endsWith(ext))) {
                    return 'file_download';
                }
                
                try {
                    if (urlLower.startsWith('http://') || urlLower.startsWith('https://')) {
                        const urlObj = new URL(url);
                        if (urlObj.hostname !== baseDomain) {
                            return 'external';
                        }
                    }
                } catch {}
                
                return 'internal';
            }
            
            function isNavigationLink(el) {
                // Determine if clicking this will navigate away
                if (el.tagName !== 'A') return false;
                
                const href = el.getAttribute('href');
                const category = getUrlCategory(href);
                
                // Safe categories
                if (['anchor', 'javascript', 'special_protocol', 'empty'].includes(category)) {
                    return false;
                }
                
                // Has interactive attributes? Not navigation
                const interactiveAttrs = [
                    'data-toggle', 'data-target', 'data-bs-toggle', 'data-bs-target',
                    'aria-expanded', 'aria-haspopup', 'aria-controls'
                ];
                
                if (interactiveAttrs.some(attr => el.hasAttribute(attr))) {
                    return false;
                }
                
                const role = el.getAttribute('role');
                if (role && ['button', 'tab', 'menuitem'].includes(role)) {
                    return false;
                }
                
                // Definitely navigation
                if (el.getAttribute('target') === '_blank') return true;
                if (category === 'file_download') return true;
                if (category === 'external') return true;
                if (category === 'internal' && href && href !== '#' && href !== '/') {
                    return true;
                }
                
                return false;
            }
            
            function getElementMetadata(el) {
                const rect = el.getBoundingClientRect();
                const text = (el.textContent || el.getAttribute('aria-label') || '').trim();
                const signature = getElementSignature(el);
                
                return {
                    index: elementIndex++,
                    signature: signature,
                    tag: el.tagName,
                    id: el.id || '',
                    classes: el.className || '',
                    text: text.substring(0, 100),
                    ariaLabel: el.getAttribute('aria-label') || '',
                    role: el.getAttribute('role') || '',
                    href: el.getAttribute('href') || '',
                    dataToggle: el.getAttribute('data-toggle') || el.getAttribute('data-bs-toggle') || '',
                    ariaExpanded: el.getAttribute('aria-expanded') || '',
                    currentlyVisible: isCurrentlyVisible(el),
                    canReveal: canRevealContent(el),
                    position: {
                        x: Math.round(rect.x),
                        y: Math.round(rect.y),
                        width: Math.round(rect.width),
                        height: Math.round(rect.height)
                    }
                };
            }
            
            function getInteractionType(el) {
                const tag = el.tagName;
                const role = el.getAttribute('role');
                
                const inMenu = el.closest('[role="menu"]') || 
                              el.closest('.dropdown-menu') ||
                              el.closest('nav');
                
                if (inMenu && (tag === 'A' || role === 'menuitem')) {
                    return 'hover_then_click';
                }
                
                if (tag === 'BUTTON' || role === 'button') return 'click';
                if (role === 'tab') return 'click';
                if (tag === 'SUMMARY') return 'click';
                
                if (el.classList.contains('carousel-control-next') ||
                    el.classList.contains('carousel-control-prev')) {
                    return 'carousel_advance';
                }
                
                return 'click';
            }
            
            function getElementContext(el) {
                const rect = el.getBoundingClientRect();
                const scrollY = window.scrollY;
                const absoluteY = rect.top + scrollY;
                
                const headerThreshold = config.HEADER_THRESHOLD || 200;
                const docHeight = document.documentElement.scrollHeight;
                const footerThreshold = config.FOOTER_THRESHOLD_FROM_BOTTOM || 500;
                
                if (absoluteY < headerThreshold) return 'header';
                if (absoluteY > docHeight - footerThreshold) return 'footer';
                return 'body';
            }
            
            function recordInteraction(el, parentSignature = null, depth = 0) {
                const metadata = getElementMetadata(el);
                const signature = metadata.signature;
                
                // Already recorded?
                if (allInteractions.has(signature)) {
                    return allInteractions.get(signature);
                }
                
                const interaction = {
                    elementId: metadata,
                    interactionType: getInteractionType(el),
                    context: getElementContext(el),
                    urlCategory: getUrlCategory(metadata.href),
                    isNavigation: isNavigationLink(el),
                    parentSignature: parentSignature,
                    depth: depth,
                    children: []
                };
                
                allInteractions.set(signature, interaction);
                return interaction;
            }
            
            function simulateInteraction(el) {
                // Try to reveal hidden content without actually navigating
                try {
                    // Scroll into view
                    el.scrollIntoView({block: 'center', behavior: 'instant'});
                    
                    // Try hover
                    const hoverEvent = new MouseEvent('mouseenter', {
                        view: window,
                        bubbles: true,
                        cancelable: true
                    });
                    el.dispatchEvent(hoverEvent);
                    
                    // Small delay for CSS transitions
                    // (we can't actually wait in this script, but the hover event is dispatched)
                    
                    return true;
                } catch {
                    return false;
                }
            }
            
            // ==================== RECURSIVE DISCOVERY ====================
            
            function discoverFromElement(el, parentSignature = null, depth = 0, maxDepth = 5) {
                if (depth > maxDepth) return;
                
                // Record this element
                const interaction = recordInteraction(el, parentSignature, depth);
                
                // If this element can reveal content, simulate interaction
                if (interaction.elementId.canReveal) {
                    simulateInteraction(el);
                    
                    // Find newly visible elements near this one
                    const nearby = findNearbyInteractiveElements(el);
                    
                    nearby.forEach(nearbyEl => {
                        if (nearbyEl !== el) {
                            discoverFromElement(
                                nearbyEl, 
                                interaction.elementId.signature, 
                                depth + 1, 
                                maxDepth
                            );
                        }
                    });
                }
            }
            
            function findNearbyInteractiveElements(parentEl) {
                // Find interactive elements near or within parent
                const nearby = [];
                
                // 1. Check children and descendants
                const descendants = parentEl.querySelectorAll('*');
                descendants.forEach(el => {
                    if (isInteractive(el)) {
                        nearby.push(el);
                    }
                });
                
                // 2. Check next siblings (for menus that appear adjacent)
                let sibling = parentEl.nextElementSibling;
                let siblingCount = 0;
                while (sibling && siblingCount < 5) {
                    if (isInteractive(sibling)) {
                        nearby.push(sibling);
                    }
                    sibling.querySelectorAll('*').forEach(el => {
                        if (isInteractive(el)) {
                            nearby.push(el);
                        }
                    });
                    sibling = sibling.nextElementSibling;
                    siblingCount++;
                }
                
                // 3. Check parent's siblings (for dropdown menus)
                if (parentEl.parentElement) {
                    const parentSiblings = Array.from(parentEl.parentElement.children);
                    parentSiblings.forEach(sib => {
                        if (sib !== parentEl && isInteractive(sib)) {
                            nearby.push(sib);
                        }
                        sib.querySelectorAll('*').forEach(el => {
                            if (isInteractive(el)) {
                                nearby.push(el);
                            }
                        });
                    });
                }
                
                return nearby;
            }
            
            // ==================== MAIN DISCOVERY ====================
            
            console.log('🔍 Starting AGGRESSIVE discovery...');
            
            // Phase 1: Find ALL potentially interactive elements (even hidden)
            const allPotentialElements = [];
            
            const comprehensiveSelectors = [
                'a', 'button', 'input[type="button"]', 'input[type="submit"]',
                '[role="button"]', '[role="tab"]', '[role="menuitem"]', '[role="link"]',
                '[onclick]', '[onmousedown]', '[onmouseup]',
                '[data-toggle]', '[data-target]', '[data-bs-toggle]', '[data-bs-target]',
                '[aria-expanded]', '[aria-haspopup]', '[aria-controls]',
                'nav *', '[role="navigation"] *', '.nav *', '.menu *', '.dropdown *',
                '.btn', '.button', '.tab', '.accordion-button', '.nav-link',
                'details summary', '[tabindex="0"]', '[style*="cursor: pointer"]'
            ];
            
            const foundElements = new Set();
            
            comprehensiveSelectors.forEach(selector => {
                try {
                    document.querySelectorAll(selector).forEach(el => {
                        if (!foundElements.has(el) && isInteractive(el)) {
                            foundElements.add(el);
                            allPotentialElements.push(el);
                        }
                    });
                } catch (e) {
                    console.error('Error with selector:', selector, e);
                }
            });
            
            console.log(`📋 Found ${allPotentialElements.length} potentially interactive elements`);
            
            // Phase 2: Process each element recursively
            allPotentialElements.forEach(el => {
                discoverFromElement(el, null, 0, 3);  // Max depth 3
            });
            
            console.log(`📊 Discovered ${allInteractions.size} total interactions`);
            
            // Phase 3: Convert Map to Array and add metadata
            const interactionsArray = Array.from(allInteractions.values());
            
            // Phase 4: Build hierarchy
            interactionsArray.forEach(interaction => {
                if (interaction.parentSignature) {
                    const parent = allInteractions.get(interaction.parentSignature);
                    if (parent) {
                        parent.children.push(interaction.elementId.signature);
                    }
                }
            });
            
            // Phase 5: Separate navigation from interactions
            const safeInteractions = interactionsArray.filter(i => !i.isNavigation);
            const navigationLinks = interactionsArray.filter(i => i.isNavigation);
            
            console.log(`✅ Safe interactions: ${safeInteractions.length}`);
            console.log(`🔗 Navigation links (skipped): ${navigationLinks.length}`);
            
            // Phase 6: Mark elements for Python
            safeInteractions.forEach(interaction => {
                try {
                    // Find element and mark it
                    const signature = interaction.elementId.signature;
                    const el = Array.from(document.querySelectorAll('*')).find(
                        e => getElementSignature(e) === signature
                    );
                    
                    if (el) {
                        el.setAttribute('data-interaction-id', interaction.elementId.index);
                        el.setAttribute('data-interaction-depth', interaction.depth);
                    }
                } catch {}
            });
            
            // Return results
            return {
                interactions: safeInteractions,
                navigation: navigationLinks,
                total: safeInteractions.length,
                totalDiscovered: interactionsArray.length,
                navigationSkipped: navigationLinks.length,
                byContext: {
                    header: safeInteractions.filter(i => i.context === 'header').length,
                    body: safeInteractions.filter(i => i.context === 'body').length,
                    footer: safeInteractions.filter(i => i.context === 'footer').length
                },
                byDepth: {
                    depth0: safeInteractions.filter(i => i.depth === 0).length,
                    depth1: safeInteractions.filter(i => i.depth === 1).length,
                    depth2: safeInteractions.filter(i => i.depth === 2).length,
                    depth3: safeInteractions.filter(i => i.depth === 3).length
                },
                hierarchy: safeInteractions.filter(i => i.depth === 0).map(i => ({
                    signature: i.elementId.signature,
                    text: i.elementId.text,
                    childCount: i.children.length,
                    children: i.children
                }))
            };
        })();
        """