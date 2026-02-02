from playwright.sync_api import sync_playwright
import time
import json
from js_discovery import JavaScriptDiscovery
from cookies import click_cookie_button_smart,close_modals,take_screenshot
from interaction_executor import InteractionExecutor,execute_from_json
url = "https://skyrizi.com"
with sync_playwright() as playwright:
  
        browser = playwright.chromium.launch(headless=False)
        page = browser.new_page()
        
        try:
            print(f"\n Navigating to: {url}")
            page.goto(url, wait_until='domcontentloaded', timeout=30000)
            
 
            print(" Waiting for page to load...")
            page.wait_for_timeout(3000)
            

            try:
                page.wait_for_load_state('networkidle', timeout=8000)
                print(" Page fully loaded (network idle)")
            except:
                print(" Network still active, continuing anyway...")
            
 
            page.wait_for_timeout(2000)
            print("\n Searching for cookie consent buttons...")
            cookie_clicked = click_cookie_button_smart(page, max_wait_time=10000)
            
            if cookie_clicked:
                print(" Cookie consent accepted")
                page.wait_for_timeout(2000)
            else:
                print("ℹ No cookie consent needed or button not found")
    
            print("\n Checking for modals to close...")
            close_modals(page, max_attempts=3)
            page.wait_for_timeout(1000)
        
            print("\n Second pass: checking for additional cookie buttons...")
            click_cookie_button_smart(page, max_wait_time=3000)
            page.wait_for_timeout(1000)
            
            print("\n Final check for any remaining modals...")
            close_modals(page, max_attempts=2)
            page.wait_for_timeout(1500)
            
            try:
                page.evaluate("window.scrollTo(0, document.body.scrollHeight)")
                page.wait_for_timeout(1000)
                page.evaluate("window.scrollTo(0, 0)")
                page.wait_for_timeout(500)
            except:
                pass
            print(f"\n Taking screenshot...")
            take_screenshot(page, filepath="full_page.jpeg", full_page=True, quality=90)
        except :
            print("prem something went wrong while handling cookies")
        elements=page.evaluate(JavaScriptDiscovery.get_complete_discovery_script())
        with open("elements.json","w") as ele:
            json.dump(elements,ele,indent=4)
        results = execute_from_json(
            page=page, 
            elements_data=elements, 
            output_dir="site_interactions"
        )

        print("i had done printing it")

        browser.close()