#!/usr/bin/env python3
"""
AnkiWeb Automation - Simple Web Interface
A simple web-based interface for AnkiWeb automation
"""

import os
import json
import threading
import time
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.options import Options
from selenium.common.exceptions import TimeoutException, NoSuchElementException
from http.server import HTTPServer, BaseHTTPRequestHandler
import urllib.parse

class AnkiWebAutomation:
    def __init__(self):
        self.is_running = False
        self.status = "Ready"
        self.logs = []
        self.driver = None
        
    def log(self, message):
        """Add log message"""
        self.logs.append(f"[{time.strftime('%H:%M:%S')}] {message}")
        print(message)  # Also print to console
        
    def start_automation(self, json_data):
        """Start automation in a separate thread"""
        if self.is_running:
            return False
            
        self.is_running = True
        self.logs = []
        self.status = "Starting..."
        
        thread = threading.Thread(target=self.run_automation, args=(json_data,))
        thread.daemon = True
        thread.start()
        return True
        
    def stop_automation(self):
        """Stop automation"""
        self.is_running = False
        self.status = "Stopping..."
        if self.driver:
            try:
                self.driver.quit()
            except:
                pass
                
    def run_automation(self, data):
        """Run the automation process"""
        try:
            self.log("=" * 50)
            self.log("Starting AnkiWeb Automation")
            self.log("=" * 50)
            
            flashcards = data['flashcards']
            deck_name = data.get('deck_name', 'Default')
            
            self.log(f"Loaded {len(flashcards)} flashcards for deck '{deck_name}'")
            
            # Setup driver
            self.status = "Setting up browser..."
            self.driver = self.setup_driver()
            
            if not self.driver:
                self.log("Failed to setup browser driver")
                return
                
            # Run automation
            success = self.navigate_and_create_flashcards(flashcards, deck_name)
            
            if success:
                self.log("✅ Automation completed successfully!")
                self.status = "Completed successfully!"
            else:
                self.log("❌ Automation failed!")
                self.status = "Failed!"
                
        except Exception as e:
            self.log(f"❌ Error: {str(e)}")
            self.status = "Error occurred!"
        finally:
            self.is_running = False
            
    def setup_driver(self):
        """Setup Chrome WebDriver"""
        try:
            self.log("Setting up Chrome WebDriver...")
            chrome_options = Options()
            chrome_options.add_argument("--no-sandbox")
            chrome_options.add_argument("--disable-dev-shm-usage")
            chrome_options.add_argument("--disable-blink-features=AutomationControlled")
            chrome_options.add_experimental_option("excludeSwitches", ["enable-automation"])
            chrome_options.add_experimental_option('useAutomationExtension', False)
            
            driver = webdriver.Chrome(options=chrome_options)
            driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
            
            self.log("✓ Chrome WebDriver setup complete")
            return driver
            
        except Exception as e:
            self.log(f"❌ Failed to setup WebDriver: {str(e)}")
            return None
            
    def navigate_and_create_flashcards(self, flashcards, deck_name):
        """Navigate to AnkiWeb and create flashcards"""
        try:
            self.status = "Navigating to AnkiWeb..."
            self.log("Navigating to https://ankiweb.net/decks...")
            self.driver.get("https://ankiweb.net/decks")
            time.sleep(2)
            
            # Check for login and auto-login
            self.log("Checking for login page...")
            time.sleep(2)  # Give page time to load
            
            # Multiple ways to detect login page
            login_indicators = [
                self.driver.find_elements(By.XPATH, "//button[contains(text(), 'Log In') or contains(text(), 'Login')]"),
                self.driver.find_elements(By.CSS_SELECTOR, "input[type='text'][placeholder*='Email']"),
                self.driver.find_elements(By.CSS_SELECTOR, "input[type='password']"),
                self.driver.find_elements(By.XPATH, "//*[contains(text(), 'Log in') or contains(text(), 'Login')]")
            ]
            
            # Check if any login indicators are found
            has_login_elements = any(len(indicator) > 0 for indicator in login_indicators)
            
            if has_login_elements or "login" in self.driver.current_url.lower():
                self.log("⚠️ Login page detected! Automatically logging in...")
                self.status = "Logging in automatically..."
                
                try:
                    # Try multiple selectors for email field
                    email_input = None
                    email_selectors = [
                        "input[type='text'][placeholder*='Email']",
                        "input[type='email']",
                        "input[name='email']",
                        "input[id*='email']"
                    ]
                    
                    for selector in email_selectors:
                        try:
                            email_input = self.driver.find_element(By.CSS_SELECTOR, selector)
                            break
                        except:
                            continue
                    
                    if email_input:
                        email_input.clear()
                        email_input.send_keys("rknptl56@gmail.com")
                        self.log("✓ Email entered")
                    else:
                        raise Exception("Could not find email input field")
                    
                    # Try multiple selectors for password field
                    password_input = None
                    password_selectors = [
                        "input[type='password']",
                        "input[name='password']",
                        "input[id*='password']"
                    ]
                    
                    for selector in password_selectors:
                        try:
                            password_input = self.driver.find_element(By.CSS_SELECTOR, selector)
                            break
                        except:
                            continue
                    
                    if password_input:
                        password_input.clear()
                        password_input.send_keys("Rikinpatel@56")
                        self.log("✓ Password entered")
                    else:
                        raise Exception("Could not find password input field")
                    
                    # Try multiple selectors for login button
                    login_button = None
                    login_button_selectors = [
                        "//button[contains(text(), 'Log In') or contains(text(), 'Login')]",
                        "//input[@type='submit']",
                        "//button[@type='submit']",
                        "//button[contains(@class, 'btn-primary')]"
                    ]
                    
                    for selector in login_button_selectors:
                        try:
                            login_button = self.driver.find_element(By.XPATH, selector)
                            break
                        except:
                            continue
                    
                    if login_button:
                        login_button.click()
                        self.log("✓ Login button clicked")
                    else:
                        raise Exception("Could not find login button")
                    
                    # Wait for login to complete
                    self.log("Waiting for login to complete...")
                    time.sleep(5)
                    
                    # Check if login was successful
                    try:
                        WebDriverWait(self.driver, 15).until(
                            lambda d: "decks" in d.current_url.lower() or 
                            len(d.find_elements(By.XPATH, "//*[contains(text(), 'deck') or contains(text(), 'Deck')]")) > 0
                        )
                        self.log("✓ Login successful! Redirected to decks page")
                    except TimeoutException:
                        self.log("⚠️ Login may have failed or page is taking longer to load")
                        # Continue anyway to see what happens
                        
                except Exception as e:
                    self.log(f"❌ Auto-login failed: {str(e)}")
                    self.log("⚠️ Please log in manually in the browser window")
                    self.status = "Please log in manually..."
                    
                    # Wait for user to log in manually
                    while self.is_running:
                        try:
                            if "login" in self.driver.current_url.lower():
                                time.sleep(1)
                                continue
                            else:
                                break
                        except:
                            break
                            
                    if not self.is_running:
                        return False
                        
                    self.log("✓ Login detected, continuing...")
            else:
                self.log("✓ Already logged in or no login required")
            
            # Click the main button
            self.status = "Finding deck button..."
            try:
                wait = WebDriverWait(self.driver, 10)
                button = wait.until(EC.element_to_be_clickable((By.XPATH, "/html/body/div/main/div[1]/div[1]/button")))
                button.click()
                self.log("✓ Main button clicked")
                time.sleep(1)
            except:
                self.log("❌ Could not find main button")
                return False
                
            # Find Add button
            self.status = "Finding Add button..."
            time.sleep(2)  # Give page time to load
            
            # Debug: Log all available links and buttons
            try:
                all_links = self.driver.find_elements(By.TAG_NAME, "a")
                all_buttons = self.driver.find_elements(By.TAG_NAME, "button")
                self.log(f"🔍 Found {len(all_links)} links and {len(all_buttons)} buttons on page")
                
                # Log some link texts for debugging
                link_texts = [link.text.strip() for link in all_links[:10] if link.text.strip()]
                button_texts = [btn.text.strip() for btn in all_buttons[:10] if btn.text.strip()]
                self.log(f"📝 Sample link texts: {link_texts}")
                self.log(f"📝 Sample button texts: {button_texts}")
            except Exception as e:
                self.log(f"⚠️ Debug info failed: {e}")
            
            add_button = None
            add_button_selectors = [
                "//a[contains(@href, 'add')]",
                "//a[contains(text(), 'Add')]",
                "//a[contains(text(), 'add')]",
                "//button[contains(text(), 'Add')]",
                "//button[contains(text(), 'add')]",
                "//*[contains(text(), 'Add') and contains(@class, 'btn')]",
                "//*[contains(text(), 'Add')]",
                "//a[contains(@class, 'btn') and contains(text(), 'Add')]",
                "//button[contains(@class, 'btn')]",
                "//a[contains(@class, 'btn')]"
            ]
            
            for i, selector in enumerate(add_button_selectors):
                try:
                    add_button = self.driver.find_element(By.XPATH, selector)
                    self.log(f"✓ Found Add button with selector {i+1}: {selector}")
                    break
                except NoSuchElementException:
                    continue
                    
            if not add_button:
                self.log("❌ Could not find Add button with any selector")
                # Try to find any clickable element that might be the add button
                try:
                    clickable_elements = self.driver.find_elements(By.XPATH, "//a | //button")
                    self.log(f"🔍 Found {len(clickable_elements)} clickable elements")
                    for elem in clickable_elements[:5]:  # Check first 5
                        try:
                            text = elem.text.strip()
                            if text and ('add' in text.lower() or 'create' in text.lower() or 'new' in text.lower()):
                                self.log(f"🎯 Potential add button found: '{text}'")
                                add_button = elem
                                break
                        except:
                            continue
                except Exception as e:
                    self.log(f"⚠️ Error searching for alternative buttons: {e}")
                
                if not add_button:
                    return False
                
            add_button.click()
            self.log("✓ Add button clicked")
            time.sleep(2)
            
            # Select deck
            self.status = "Selecting deck..."
            if not self.select_deck(deck_name):
                self.log("⚠️ Could not select deck, continuing with default...")
                
            # Create flashcards
            self.status = "Creating flashcards..."
            successful_adds = 0
            failed_adds = 0
            
            for i, card in enumerate(flashcards, 1):
                if not self.is_running:
                    break
                    
                self.status = f"Creating flashcard {i}/{len(flashcards)}"
                self.log(f"--- Adding Flashcard {i}/{len(flashcards)} ---")
                self.log(f"Front: {card['front']}")
                self.log(f"Back: {card['back']}")
                
                if self.fill_flashcard_fields(card['front'], card['back']):
                    self.log("✓ Fields filled successfully!")
                    time.sleep(0.5)
                    
                    if self.click_add_button():
                        self.log("✓ Flashcard added successfully!")
                        successful_adds += 1
                    else:
                        self.log("❌ Failed to add flashcard")
                        failed_adds += 1
                else:
                    self.log("❌ Failed to fill fields")
                    failed_adds += 1
                    
                time.sleep(0.2)
                
            # Summary
            self.log(f"\n📊 Summary:")
            self.log(f"✅ Successfully added: {successful_adds} flashcards")
            self.log(f"❌ Failed to add: {failed_adds} flashcards")
            self.log(f"📈 Success rate: {(successful_adds/(successful_adds+failed_adds)*100):.1f}%")
            
            return successful_adds > 0
            
        except Exception as e:
            self.log(f"❌ Error during automation: {str(e)}")
            return False
        finally:
            if self.driver:
                self.log("Closing browser...")
                self.driver.quit()
                
    def select_deck(self, deck_name):
        """Select the specified deck from the dropdown"""
        try:
            self.log(f"🔍 Checking deck selection for: '{deck_name}'")
            time.sleep(1)
            
            # Find the Deck span
            deck_span = None
            try:
                deck_span = self.driver.find_element(By.XPATH, "//span[@class='col-2 col-form-label' and text()='Deck']")
                self.log("✓ Found Deck span!")
            except NoSuchElementException:
                try:
                    deck_span = self.driver.find_element(By.XPATH, "//span[text()='Deck']")
                    self.log("✓ Found Deck span with text only")
                except NoSuchElementException:
                    self.log("❌ Could not find Deck span")
                    return False
            
            if deck_span:
                # Find the dropdown container
                try:
                    dropdown_container = deck_span.find_element(By.XPATH, "./following-sibling::div//div[@class='value-container svelte-82qwg8']")
                    self.log("✓ Found dropdown container!")
                    
                    # Check current selection
                    try:
                        selected_item = dropdown_container.find_element(By.XPATH, ".//div[@class='selected-item svelte-82qwg8']")
                        current_deck = selected_item.text.strip()
                        self.log(f"📋 Current selected deck: '{current_deck}'")
                        
                        if current_deck == deck_name:
                            self.log(f"✅ Deck '{deck_name}' is already selected!")
                            return True
                        else:
                            self.log(f"🔄 Need to change from '{current_deck}' to '{deck_name}'")
                            
                            # Click the dropdown to open it
                            dropdown_container.click()
                            self.log("✓ Clicked dropdown to open it")
                            time.sleep(1)
                            
                            # Look for the deck option in the dropdown
                            try:
                                deck_option = self.driver.find_element(By.XPATH, f"//div[contains(text(), '{deck_name}')]")
                                deck_option.click()
                                self.log(f"✅ Selected deck '{deck_name}'!")
                                time.sleep(0.5)
                                return True
                            except NoSuchElementException:
                                self.log(f"❌ Could not find deck option '{deck_name}' in dropdown")
                                return False
                                
                    except NoSuchElementException:
                        self.log("❌ Could not find selected item in dropdown")
                        return False
                        
                except NoSuchElementException:
                    self.log("❌ Could not find dropdown container")
                    return False
                    
            return False
            
        except Exception as e:
            self.log(f"❌ Error in deck selection: {str(e)}")
            return False
            
    def fill_flashcard_fields(self, front_text, back_text):
        """Fill the front and back fields with the provided text"""
        try:
            # Use JavaScript to fill fields directly - much faster than Selenium's send_keys
            front_text_escaped = front_text.replace("'", "\\'").replace('"', '\\"')
            back_text_escaped = back_text.replace("'", "\\'").replace('"', '\\"')
            
            js_script = f"""
            // Find front field
            var frontField = document.querySelector("div[contenteditable='true']");
            if (frontField) {{
                frontField.innerHTML = '{front_text_escaped}';
                frontField.dispatchEvent(new Event('input', {{ bubbles: true }}));
            }}
            
            // Find back field (second contenteditable div)
            var contentEditableDivs = document.querySelectorAll("div[contenteditable='true']");
            if (contentEditableDivs.length > 1) {{
                var backField = contentEditableDivs[1];
                backField.innerHTML = '{back_text_escaped}';
                backField.dispatchEvent(new Event('input', {{ bubbles: true }}));
            }}
            
            return true;
            """
            
            self.driver.execute_script(js_script)
            return True
            
        except Exception as e:
            self.log(f"JavaScript method failed, trying Selenium fallback: {e}")
            try:
                # Fallback to Selenium method
                front_field = self.driver.find_element(By.XPATH, "//div[@class='form-group row mt-2']//span[text()='Front']/following-sibling::div//div[@contenteditable='true']")
                front_field.clear()
                front_field.send_keys(front_text)
                
                back_field = self.driver.find_element(By.XPATH, "//div[@class='form-group row mt-2']//span[text()='Back']/following-sibling::div//div[@contenteditable='true']")
                back_field.clear()
                back_field.send_keys(back_text)
                
                return True
                
            except Exception as e2:
                self.log(f"Error filling flashcard fields: {e2}")
                return False
                
    def click_add_button(self):
        """Click the add button to save the flashcard"""
        try:
            # Use JavaScript to click the add button directly - much faster
            click_script = """
            var addButton = document.querySelector("button[class*='btn-primary']");
            if (addButton && addButton.textContent.includes('Add')) {
                addButton.click();
                return true;
            }
            return false;
            """
            
            click_result = self.driver.execute_script(click_script)
            if click_result:
                time.sleep(0.3)
                return True
            else:
                # Fallback to Selenium method
                add_save_button = self.driver.find_element(By.XPATH, "//button[contains(@class, 'btn-primary') and contains(text(), 'Add')]")
                add_save_button.click()
                time.sleep(0.5)
                return True
                
        except Exception as e:
            self.log(f"Error clicking add button: {e}")
            return False

# Global automation instance
automation = AnkiWebAutomation()

class WebHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path == '/':
            self.send_response(200)
            self.send_header('Content-type', 'text/html')
            self.end_headers()
            
            html = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>AnkiWeb Flashcard Automation</title>
    <link href="https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap" rel="stylesheet">
    <link href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.4.0/css/all.min.css" rel="stylesheet">
    <style>
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }
        
        body {
            font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
            padding: 20px;
            color: #2d3748;
        }
        
        .app-container {
            max-width: 1200px;
            margin: 0 auto;
            background: rgba(255, 255, 255, 0.95);
            backdrop-filter: blur(20px);
            border-radius: 24px;
            box-shadow: 0 25px 50px rgba(0, 0, 0, 0.15);
            overflow: hidden;
        }
        
        .header {
            background: linear-gradient(135deg, #4f46e5 0%, #7c3aed 100%);
            color: white;
            padding: 40px;
            text-align: center;
            position: relative;
            overflow: hidden;
        }
        
        .header::before {
            content: '';
            position: absolute;
            top: -50%;
            left: -50%;
            width: 200%;
            height: 200%;
            background: radial-gradient(circle, rgba(255,255,255,0.1) 0%, transparent 70%);
            animation: float 6s ease-in-out infinite;
        }
        
        @keyframes float {
            0%, 100% { transform: translateY(0px) rotate(0deg); }
            50% { transform: translateY(-20px) rotate(180deg); }
        }
        
        .header-content {
            position: relative;
            z-index: 1;
        }
        
        .app-title {
            font-size: 2.5rem;
            font-weight: 700;
            margin-bottom: 10px;
            text-shadow: 0 2px 4px rgba(0,0,0,0.3);
        }
        
        .app-subtitle {
            font-size: 1.1rem;
            opacity: 0.9;
            font-weight: 300;
        }
        
        .main-content {
            padding: 40px;
        }
        
        .card {
            background: white;
            border-radius: 16px;
            padding: 24px;
            margin-bottom: 24px;
            box-shadow: 0 4px 6px rgba(0, 0, 0, 0.05);
            border: 1px solid rgba(0, 0, 0, 0.05);
            transition: all 0.3s ease;
        }
        
        .card:hover {
            box-shadow: 0 8px 25px rgba(0, 0, 0, 0.1);
            transform: translateY(-2px);
        }
        
        .card-title {
            font-size: 1.25rem;
            font-weight: 600;
            margin-bottom: 16px;
            color: #1a202c;
            display: flex;
            align-items: center;
            gap: 8px;
        }
        
        .example-card {
            background: linear-gradient(135deg, #f7fafc 0%, #edf2f7 100%);
            border-left: 4px solid #4f46e5;
        }
        
        .example-code {
            background: #1a202c;
            color: #e2e8f0;
            padding: 20px;
            border-radius: 12px;
            font-family: 'JetBrains Mono', 'Fira Code', monospace;
            font-size: 14px;
            line-height: 1.6;
            overflow-x: auto;
            margin-top: 16px;
        }
        
        .form-group {
            margin-bottom: 24px;
        }
        
        .form-label {
            display: block;
            font-weight: 500;
            margin-bottom: 8px;
            color: #374151;
            font-size: 0.95rem;
        }
        
        .json-input {
            width: 100%;
            min-height: 200px;
            padding: 16px;
            border: 2px solid #e5e7eb;
            border-radius: 12px;
            font-family: 'JetBrains Mono', 'Fira Code', monospace;
            font-size: 14px;
            line-height: 1.6;
            background: #fafafa;
            transition: all 0.3s ease;
            resize: vertical;
        }
        
        .json-input:focus {
            outline: none;
            border-color: #4f46e5;
            background: white;
            box-shadow: 0 0 0 3px rgba(79, 70, 229, 0.1);
        }
        
        .button-group {
            display: flex;
            gap: 12px;
            margin-bottom: 24px;
        }
        
        .btn {
            padding: 12px 24px;
            border: none;
            border-radius: 12px;
            font-weight: 500;
            font-size: 0.95rem;
            cursor: pointer;
            transition: all 0.3s ease;
            display: flex;
            align-items: center;
            gap: 8px;
            text-decoration: none;
            position: relative;
            overflow: hidden;
        }
        
        .btn::before {
            content: '';
            position: absolute;
            top: 0;
            left: -100%;
            width: 100%;
            height: 100%;
            background: linear-gradient(90deg, transparent, rgba(255,255,255,0.2), transparent);
            transition: left 0.5s;
        }
        
        .btn:hover::before {
            left: 100%;
        }
        
        .btn-primary {
            background: linear-gradient(135deg, #4f46e5 0%, #7c3aed 100%);
            color: white;
            box-shadow: 0 4px 15px rgba(79, 70, 229, 0.4);
        }
        
        .btn-primary:hover {
            transform: translateY(-2px);
            box-shadow: 0 8px 25px rgba(79, 70, 229, 0.6);
        }
        
        .btn-danger {
            background: linear-gradient(135deg, #ef4444 0%, #dc2626 100%);
            color: white;
            box-shadow: 0 4px 15px rgba(239, 68, 68, 0.4);
        }
        
        .btn-danger:hover {
            transform: translateY(-2px);
            box-shadow: 0 8px 25px rgba(239, 68, 68, 0.6);
        }
        
        .btn:disabled {
            opacity: 0.6;
            cursor: not-allowed;
            transform: none !important;
            box-shadow: none !important;
        }
        
        .status-card {
            margin-bottom: 24px;
        }
        
        .status {
            padding: 16px 20px;
            border-radius: 12px;
            font-weight: 500;
            display: flex;
            align-items: center;
            gap: 10px;
            transition: all 0.3s ease;
        }
        
        .status.ready {
            background: linear-gradient(135deg, #d1fae5 0%, #a7f3d0 100%);
            color: #065f46;
            border-left: 4px solid #10b981;
        }
        
        .status.running {
            background: linear-gradient(135deg, #fef3c7 0%, #fde68a 100%);
            color: #92400e;
            border-left: 4px solid #f59e0b;
        }
        
        .status.error {
            background: linear-gradient(135deg, #fee2e2 0%, #fecaca 100%);
            color: #991b1b;
            border-left: 4px solid #ef4444;
        }
        
        .status.success {
            background: linear-gradient(135deg, #dbeafe 0%, #bfdbfe 100%);
            color: #1e40af;
            border-left: 4px solid #3b82f6;
        }
        
        .logs-container {
            background: #1a202c;
            border-radius: 12px;
            padding: 20px;
            height: 300px;
            overflow-y: auto;
            font-family: 'JetBrains Mono', 'Fira Code', monospace;
            font-size: 13px;
            line-height: 1.5;
            color: #e2e8f0;
            border: 1px solid #374151;
        }
        
        .logs-container::-webkit-scrollbar {
            width: 8px;
        }
        
        .logs-container::-webkit-scrollbar-track {
            background: #2d3748;
            border-radius: 4px;
        }
        
        .logs-container::-webkit-scrollbar-thumb {
            background: #4a5568;
            border-radius: 4px;
        }
        
        .logs-container::-webkit-scrollbar-thumb:hover {
            background: #718096;
        }
        
        .log-entry {
            margin-bottom: 4px;
            padding: 2px 0;
        }
        
        .log-timestamp {
            color: #a0aec0;
            margin-right: 8px;
        }
        
        .log-success { color: #68d391; }
        .log-error { color: #fc8181; }
        .log-warning { color: #f6e05e; }
        .log-info { color: #63b3ed; }
        
        .stats-grid {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
            gap: 16px;
            margin-top: 20px;
        }
        
        .stat-card {
            background: white;
            padding: 20px;
            border-radius: 12px;
            text-align: center;
            box-shadow: 0 2px 4px rgba(0,0,0,0.05);
            border: 1px solid rgba(0,0,0,0.05);
        }
        
        .stat-number {
            font-size: 2rem;
            font-weight: 700;
            color: #4f46e5;
            margin-bottom: 4px;
        }
        
        .stat-label {
            color: #6b7280;
            font-size: 0.875rem;
            font-weight: 500;
        }
        
        @media (max-width: 768px) {
            body { padding: 10px; }
            .main-content { padding: 20px; }
            .header { padding: 30px 20px; }
            .app-title { font-size: 2rem; }
            .button-group { flex-direction: column; }
            .btn { justify-content: center; }
        }
    </style>
</head>
<body>
    <div class="app-container">
        <div class="header">
            <div class="header-content">
                <h1 class="app-title">
                    <i class="fas fa-rocket"></i>
                    AnkiWeb Flashcard Automation
                </h1>
                <p class="app-subtitle">Professional-grade automation for seamless flashcard creation</p>
            </div>
        </div>
        
        <div class="main-content">
            <div class="card example-card">
                <h3 class="card-title">
                    <i class="fas fa-code"></i>
                    Example JSON Format
                </h3>
                <div class="example-code">
{
  "deck_name": "My Study Deck",
  "flashcards": [
    {"front": "What is the capital of Japan?", "back": "Tokyo"},
    {"front": "Who wrote 'Romeo and Juliet'?", "back": "William Shakespeare"},
    {"front": "What is the chemical symbol for gold?", "back": "Au"}
  ]
}
                </div>
            </div>
            
            <div class="card">
                <h3 class="card-title">
                    <i class="fas fa-edit"></i>
                    Flashcard Data Input
                </h3>
                <div class="form-group">
                    <label for="jsonInput" class="form-label">Paste your flashcards JSON here:</label>
                    <textarea id="jsonInput" class="json-input" placeholder="Paste your JSON data here..."></textarea>
                </div>
            </div>
            
            <div class="card">
                <h3 class="card-title">
                    <i class="fas fa-play-circle"></i>
                    Automation Controls
                </h3>
                <div class="button-group">
                    <button id="startBtn" class="btn btn-primary" onclick="startAutomation()">
                        <i class="fas fa-play"></i>
                        Start Automation
                    </button>
                    <button id="stopBtn" class="btn btn-danger" onclick="stopAutomation()" disabled>
                        <i class="fas fa-stop"></i>
                        Stop Automation
                    </button>
                </div>
            </div>
            
            <div class="card status-card">
                <h3 class="card-title">
                    <i class="fas fa-info-circle"></i>
                    Status
                </h3>
                <div id="status" class="status ready">
                    <i class="fas fa-check-circle"></i>
                    Ready to start automation...
                </div>
            </div>
            
            <div class="card">
                <h3 class="card-title">
                    <i class="fas fa-terminal"></i>
                    Live Logs
                </h3>
                <div id="logs" class="logs-container"></div>
            </div>
        </div>
    </div>

    <script>
        function updateStatus(status, className) {
            const statusEl = document.getElementById('status');
            const iconMap = {
                'ready': 'fas fa-check-circle',
                'running': 'fas fa-spinner fa-spin',
                'error': 'fas fa-exclamation-triangle',
                'success': 'fas fa-check-circle'
            };
            
            statusEl.innerHTML = `<i class="${iconMap[className] || 'fas fa-info-circle'}"></i> ${status}`;
            statusEl.className = 'status ' + className;
        }
        
        function addLog(message) {
            const logsEl = document.getElementById('logs');
            const timestamp = new Date().toLocaleTimeString();
            const logEntry = document.createElement('div');
            logEntry.className = 'log-entry';
            
            // Color code different types of messages
            let logClass = 'log-info';
            if (message.includes('✓') || message.includes('✅')) logClass = 'log-success';
            else if (message.includes('❌') || message.includes('Error')) logClass = 'log-error';
            else if (message.includes('⚠️') || message.includes('Warning')) logClass = 'log-warning';
            
            logEntry.innerHTML = `<span class="log-timestamp">[${timestamp}]</span><span class="${logClass}">${message}</span>`;
            logsEl.appendChild(logEntry);
            logsEl.scrollTop = logsEl.scrollHeight;
        }
        
        function startAutomation() {
            const jsonInput = document.getElementById('jsonInput').value.trim();
            
            if (!jsonInput) {
                showNotification('Please paste your JSON data first!', 'warning');
                return;
            }
            
            try {
                const data = JSON.parse(jsonInput);
                if (!data.flashcards || !Array.isArray(data.flashcards)) {
                    showNotification('JSON must contain a "flashcards" array!', 'error');
                    return;
                }
                if (data.flashcards.length === 0) {
                    showNotification('Flashcards array cannot be empty!', 'error');
                    return;
                }
            } catch (e) {
                showNotification('Invalid JSON format: ' + e.message, 'error');
                return;
            }
            
            document.getElementById('startBtn').disabled = true;
            document.getElementById('stopBtn').disabled = false;
            updateStatus('Starting automation...', 'running');
            document.getElementById('logs').innerHTML = '';
            
            fetch('/start', {
                method: 'POST',
                headers: {'Content-Type': 'application/json'},
                body: jsonInput
            }).then(response => response.json()).then(data => {
                if (data.success) {
                    updateStatus('Automation started successfully!', 'running');
                    showNotification('Automation started!', 'success');
                    pollStatus();
                } else {
                    updateStatus('Failed to start automation', 'error');
                    showNotification('Failed to start automation', 'error');
                    document.getElementById('startBtn').disabled = false;
                    document.getElementById('stopBtn').disabled = true;
                }
            }).catch(error => {
                updateStatus('Error: ' + error.message, 'error');
                showNotification('Error starting automation', 'error');
                document.getElementById('startBtn').disabled = false;
                document.getElementById('stopBtn').disabled = true;
            });
        }
        
        function stopAutomation() {
            fetch('/stop', {method: 'POST'}).then(response => response.json()).then(data => {
                updateStatus('Stopping automation...', 'running');
                document.getElementById('startBtn').disabled = false;
                document.getElementById('stopBtn').disabled = true;
            });
        }
        
        function pollStatus() {
            fetch('/status').then(response => response.json()).then(data => {
                updateStatus(data.status, data.is_running ? 'running' : 'ready');
                
                // Update logs
                if (data.logs && data.logs.length > 0) {
                    const logsEl = document.getElementById('logs');
                    const currentLogs = logsEl.innerHTML.split('<br>').filter(line => line.trim());
                    if (data.logs.length > currentLogs.length) {
                        logsEl.innerHTML = data.logs.join('<br>') + '<br>';
                        logsEl.scrollTop = logsEl.scrollHeight;
                    }
                }
                
                if (data.is_running) {
                    setTimeout(pollStatus, 1000);
                } else {
                    document.getElementById('startBtn').disabled = false;
                    document.getElementById('stopBtn').disabled = true;
                    if (data.status === 'Completed successfully!') {
                        showNotification('Automation completed successfully!', 'success');
                    } else if (data.status === 'Failed!') {
                        showNotification('Automation failed', 'error');
                    }
                }
            }).catch(error => {
                console.error('Error polling status:', error);
                setTimeout(pollStatus, 2000);
            });
        }
        
        function showNotification(message, type) {
            // Create notification element
            const notification = document.createElement('div');
            notification.style.cssText = `
                position: fixed;
                top: 20px;
                right: 20px;
                padding: 16px 20px;
                border-radius: 12px;
                color: white;
                font-weight: 500;
                z-index: 1000;
                transform: translateX(100%);
                transition: transform 0.3s ease;
                max-width: 300px;
                box-shadow: 0 8px 25px rgba(0,0,0,0.15);
            `;
            
            const colors = {
                'success': 'linear-gradient(135deg, #10b981 0%, #059669 100%)',
                'error': 'linear-gradient(135deg, #ef4444 0%, #dc2626 100%)',
                'warning': 'linear-gradient(135deg, #f59e0b 0%, #d97706 100%)',
                'info': 'linear-gradient(135deg, #3b82f6 0%, #2563eb 100%)'
            };
            
            notification.style.background = colors[type] || colors.info;
            notification.textContent = message;
            
            document.body.appendChild(notification);
            
            // Animate in
            setTimeout(() => {
                notification.style.transform = 'translateX(0)';
            }, 100);
            
            // Remove after 3 seconds
            setTimeout(() => {
                notification.style.transform = 'translateX(100%)';
                setTimeout(() => {
                    document.body.removeChild(notification);
                }, 300);
            }, 3000);
        }
        
        // Add interactive effects
        document.addEventListener('DOMContentLoaded', function() {
            // Add hover effects to cards
            const cards = document.querySelectorAll('.card');
            cards.forEach(card => {
                card.addEventListener('mouseenter', function() {
                    this.style.transform = 'translateY(-4px)';
                });
                
                card.addEventListener('mouseleave', function() {
                    this.style.transform = 'translateY(0)';
                });
            });
        });
        
        // Load example JSON
        document.getElementById('jsonInput').value = `{
  "deck_name": "My Study Deck",
  "flashcards": [
    {"front": "What is the capital of Japan?", "back": "Tokyo"},
    {"front": "Who wrote 'Romeo and Juliet'?", "back": "William Shakespeare"},
    {"front": "What is the chemical symbol for gold?", "back": "Au"},
    {"front": "In which year did World War II end?", "back": "1945"},
    {"front": "What is the largest planet in our solar system?", "back": "Jupiter"}
  ]
}`;
    </script>
</body>
</html>
            """
            self.wfile.write(html.encode())
            
        elif self.path == '/status':
            self.send_response(200)
            self.send_header('Content-type', 'application/json')
            self.end_headers()
            
            response = {
                'is_running': automation.is_running,
                'status': automation.status,
                'logs': automation.logs
            }
            self.wfile.write(json.dumps(response).encode())
            
    def do_POST(self):
        if self.path == '/start':
            content_length = int(self.headers['Content-Length'])
            post_data = self.rfile.read(content_length)
            
            try:
                json_data = json.loads(post_data.decode())
                success = automation.start_automation(json_data)
                
                self.send_response(200)
                self.send_header('Content-type', 'application/json')
                self.end_headers()
                self.wfile.write(json.dumps({'success': success}).encode())
                
            except Exception as e:
                self.send_response(400)
                self.send_header('Content-type', 'application/json')
                self.end_headers()
                self.wfile.write(json.dumps({'success': False, 'error': str(e)}).encode())
                
        elif self.path == '/stop':
            automation.stop_automation()
            
            self.send_response(200)
            self.send_header('Content-type', 'application/json')
            self.end_headers()
            self.wfile.write(json.dumps({'success': True}).encode())

def main():
    print("🚀 Starting AnkiWeb Automation Web Interface...")
    print("📱 Open your browser and go to: http://localhost:8080")
    print("🛑 Press Ctrl+C to stop the server")
    
    server = HTTPServer(('localhost', 8080), WebHandler)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\n🛑 Server stopped")
        server.shutdown()

if __name__ == "__main__":
    main()
