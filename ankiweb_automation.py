#!/usr/bin/env python3
"""
Web automation script to navigate to Ankiweb.net/decks and click a specific button.
"""

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.common.exceptions import TimeoutException, NoSuchElementException
from selenium.webdriver.common.keys import Keys
import time
import sys
import json
import random

def setup_driver():
    """Set up Chrome WebDriver with appropriate options - optimized for speed."""
    chrome_options = Options()
    # Uncomment the next line if you want to run headless (without browser window)
    # chrome_options.add_argument("--headless")
    chrome_options.add_argument("--no-sandbox")
    chrome_options.add_argument("--disable-dev-shm-usage")
    chrome_options.add_argument("--disable-blink-features=AutomationControlled")
    chrome_options.add_argument("--disable-extensions")
    chrome_options.add_argument("--disable-plugins")
    chrome_options.add_argument("--disable-images")  # Faster loading
    chrome_options.add_argument("--disable-web-security")
    chrome_options.add_argument("--disable-features=VizDisplayCompositor")
    chrome_options.add_argument("--disable-background-timer-throttling")
    chrome_options.add_argument("--disable-backgrounding-occluded-windows")
    chrome_options.add_argument("--disable-renderer-backgrounding")
    chrome_options.add_experimental_option("excludeSwitches", ["enable-automation"])
    chrome_options.add_experimental_option('useAutomationExtension', False)
    
    try:
        # Try to use ChromeDriverManager to automatically download the driver
        from webdriver_manager.chrome import ChromeDriverManager
        from webdriver_manager.core.utils import ChromeType
        
        # Clear any cached drivers that might be corrupted
        import os
        import shutil
        wdm_cache = os.path.expanduser("~/.wdm")
        if os.path.exists(wdm_cache):
            try:
                shutil.rmtree(wdm_cache)
                print("Cleared corrupted ChromeDriver cache")
            except:
                pass
        
        # Download fresh ChromeDriver
        driver_path = ChromeDriverManager(chrome_type=ChromeType.CHROMIUM).install()
        print(f"Using ChromeDriver at: {driver_path}")
        
        service = Service(driver_path)
        driver = webdriver.Chrome(service=service, options=chrome_options)
        
    except Exception as e:
        print(f"ChromeDriverManager failed: {e}")
        print("Trying system ChromeDriver...")
        try:
            driver = webdriver.Chrome(options=chrome_options)
        except Exception as e2:
            print(f"System ChromeDriver also failed: {e2}")
            print("Please install ChromeDriver manually or check your Chrome installation")
            raise e2
    
    # Execute script to remove webdriver property
    driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
    
    return driver

def load_flashcards():
    """Load flashcards and deck name from JSON file."""
    try:
        with open('flashcards.json', 'r') as f:
            data = json.load(f)
            return data['flashcards'], data.get('deck_name', 'Default')
    except FileNotFoundError:
        print("Error: flashcards.json not found!")
        return [], 'Default'
    except json.JSONDecodeError:
        print("Error: Invalid JSON in flashcards.json!")
        return [], 'Default'

def select_deck(driver, deck_name):
    """Check if the specified deck is already selected, or select it from the dropdown."""
    try:
        print(f"🔍 Checking deck selection for: '{deck_name}'")
        
        # Wait a moment for the page to load
        time.sleep(2)
        
        # Simple approach: look for the Deck span and then find the dropdown after it
        print("🔍 Looking for Deck span...")
        
        # Find the Deck span
        deck_span = None
        try:
            deck_span = driver.find_element(By.XPATH, "//span[@class='col-2 col-form-label' and text()='Deck']")
            print("✓ Found Deck span!")
        except NoSuchElementException:
            print("❌ Could not find Deck span with exact class")
            try:
                deck_span = driver.find_element(By.XPATH, "//span[text()='Deck']")
                print("✓ Found Deck span with text only")
            except NoSuchElementException:
                print("❌ Could not find Deck span at all")
                return False
        
        if deck_span:
            # Find the dropdown container that follows the Deck span
            try:
                # Look for the dropdown container in the same row
                dropdown_container = deck_span.find_element(By.XPATH, "./following-sibling::div//div[@class='value-container svelte-82qwg8']")
                print("✓ Found dropdown container!")
                
                # Check current selection
                try:
                    selected_item = dropdown_container.find_element(By.XPATH, ".//div[@class='selected-item svelte-82qwg8']")
                    current_deck = selected_item.text.strip()
                    print(f"📋 Current selected deck: '{current_deck}'")
                    
                    if current_deck == deck_name:
                        print(f"✅ Deck '{deck_name}' is already selected!")
                        return True
                    else:
                        print(f"🔄 Need to change from '{current_deck}' to '{deck_name}'")
                        
                        # Click the dropdown to open it
                        dropdown_container.click()
                        print("✓ Clicked dropdown to open it")
                        time.sleep(1)
                        
                        # Look for the deck option in the dropdown
                        try:
                            deck_option = driver.find_element(By.XPATH, f"//div[contains(text(), '{deck_name}')]")
                            deck_option.click()
                            print(f"✅ Selected deck '{deck_name}'!")
                            time.sleep(0.5)
                            return True
                        except NoSuchElementException:
                            print(f"❌ Could not find deck option '{deck_name}' in dropdown")
                            return False
                            
                except NoSuchElementException:
                    print("❌ Could not find selected item in dropdown")
                    return False
                    
            except NoSuchElementException:
                print("❌ Could not find dropdown container")
                return False
                
        return False
        
    except Exception as e:
        print(f"❌ Error in deck selection: {e}")
        return False

def fill_flashcard_fields(driver, front_text, back_text):
    """Fill the front and back fields with the provided text - optimized for speed."""
    try:
        # Use JavaScript to fill fields directly - much faster than Selenium's send_keys
        # Escape single quotes properly for JavaScript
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
        
        result = driver.execute_script(js_script)
        print(f"✓ Fields filled instantly with JavaScript")
        return True
        
    except Exception as e:
        print(f"JavaScript method failed, falling back to Selenium: {e}")
        try:
            # Fallback to original method if JavaScript fails
            front_field = driver.find_element(By.XPATH, "//div[@class='form-group row mt-2']//span[text()='Front']/following-sibling::div//div[@contenteditable='true']")
            front_field.clear()
            front_field.send_keys(front_text)
            
            back_field = driver.find_element(By.XPATH, "//div[@class='form-group row mt-2']//span[text()='Back']/following-sibling::div//div[@contenteditable='true']")
            back_field.clear()
            back_field.send_keys(back_text)
            
            print("✓ Fields filled with Selenium fallback")
            return True
            
        except Exception as e2:
            print(f"Error filling flashcard fields: {e2}")
            return False

def navigate_and_click_button():
    """Navigate to Ankiweb.net/decks and click the specified button, then add flashcards."""
    driver = None
    
    try:
        print("Setting up Chrome WebDriver...")
        driver = setup_driver()
        
        print("Navigating to https://ankiweb.net/decks...")
        driver.get("https://ankiweb.net/decks")
        
        # Wait for the page to load - reduced wait time
        print("Waiting for page to load...")
        time.sleep(1.5)  # Reduced from 3 seconds
        
        # Check if we need to log in first
        login_buttons = driver.find_elements(By.XPATH, "//button[contains(text(), 'Log In') or contains(text(), 'Login')]")
        if login_buttons:
            print("⚠️  Login required! Automatically logging in...")
            
            # Find email input field
            email_input = driver.find_element(By.CSS_SELECTOR, "input[type='text'][placeholder='Email']")
            email_input.clear()
            email_input.send_keys("rknptl56@gmail.com")
            print("✓ Email entered")
            
            # Find password input field
            password_input = driver.find_element(By.CSS_SELECTOR, "input[type='password'][placeholder='Password']")
            password_input.clear()
            password_input.send_keys("Rikinpatel@56")
            print("✓ Password entered")
            
            # Click the login button
            login_button = driver.find_element(By.XPATH, "//button[contains(text(), 'Log In') or contains(text(), 'Login')]")
            login_button.click()
            print("✓ Login button clicked")
            
            # Wait for login to complete - reduced wait time
            print("Waiting for login to complete...")
            time.sleep(2.5)  # Reduced from 5 seconds
            
            # Check if login was successful by looking for the decks page
            try:
                # Wait for the page to redirect to decks or show deck-related content
                WebDriverWait(driver, 10).until(
                    lambda d: "decks" in d.current_url.lower() or 
                    len(d.find_elements(By.XPATH, "//*[contains(text(), 'deck') or contains(text(), 'Deck')]")) > 0
                )
                print("✓ Login successful! Redirected to decks page")
            except TimeoutException:
                print("⚠️  Login may have failed or page is taking longer to load")
                # Continue anyway to see what happens
        
        # Wait for the specific button to be present and clickable
        print("Looking for the button with XPath: /html/body/div/main/div[1]/div[1]/button")
        
        try:
            # Wait up to 10 seconds for the element to be clickable
            wait = WebDriverWait(driver, 10)
            button = wait.until(EC.element_to_be_clickable((By.XPATH, "/html/body/div/main/div[1]/div[1]/button")))
            
            print("Button found! Clicking the button...")
            button.click()
            print("Button clicked successfully!")
            
            # Minimal wait to see the result
            time.sleep(0.5)  # Reduced from 2 seconds
            
        except TimeoutException:
            print("Error: The button was not found or not clickable within 10 seconds.")
            print("This could be because:")
            print("1. The page structure has changed")
            print("2. You need to log in first")
            print("3. The element is not yet loaded")
            
            # Try to find alternative buttons or elements
            print("\nLooking for alternative buttons...")
            buttons = driver.find_elements(By.TAG_NAME, "button")
            print(f"Found {len(buttons)} buttons on the page:")
            for i, btn in enumerate(buttons[:5]):  # Show first 5 buttons
                try:
                    text = btn.text.strip()
                    if text:
                        print(f"  Button {i+1}: '{text}'")
                except:
                    print(f"  Button {i+1}: (no text)")
            
            return False
            
        except NoSuchElementException:
            print("Error: The button element was not found.")
            return False
        
        # Now look for the "Add" button and click it
        print("\nLooking for the 'Add' button...")
        
        # Wait a moment for the page to fully load
        time.sleep(1)
        
        # Try multiple ways to find the Add button with more comprehensive selectors
        add_button = None
        add_button_selectors = [
            "//a[@href='https://ankiuser.net:/add' and contains(text(), 'Add')]",
            "//a[contains(@href, 'add') and contains(text(), 'Add')]",
            "//a[contains(text(), 'Add')]",
            "//button[contains(text(), 'Add')]",
            "//a[contains(text(), 'Add') and contains(@href, 'ankiuser')]",
            "//a[contains(@href, 'ankiuser') and contains(text(), 'Add')]",
            "//*[contains(text(), 'Add') and contains(@href, 'add')]",
            "//a[contains(@href, '/add')]",
            "//a[contains(@href, 'add')]"
        ]
        
        for selector in add_button_selectors:
            try:
                add_button = driver.find_element(By.XPATH, selector)
                print(f"Add button found using selector: {selector}")
                break
            except NoSuchElementException:
                continue
        
        if add_button:
            try:
                print("Add button found! Clicking...")
                add_button.click()
                print("✓ Add button clicked successfully!")
                
                # Wait for the add page to load - reduced wait time
                time.sleep(1.5)  # Reduced from 3 seconds
                
            except Exception as e:
                print(f"Error clicking Add button: {e}")
                return False
        else:
            print("Error: Add button not found with any selector.")
            print("Available links on the page:")
            links = driver.find_elements(By.TAG_NAME, "a")
            for i, link in enumerate(links[:15]):  # Show first 15 links
                try:
                    href = link.get_attribute("href")
                    text = link.text.strip()
                    if text:
                        print(f"  Link {i+1}: '{text}' -> {href}")
                except:
                    pass
            
            # Also check for buttons
            print("\nAvailable buttons on the page:")
            buttons = driver.find_elements(By.TAG_NAME, "button")
            for i, btn in enumerate(buttons[:10]):
                try:
                    text = btn.text.strip()
                    if text:
                        print(f"  Button {i+1}: '{text}'")
                except:
                    pass
            
            # Try to find any element containing "add" (case insensitive)
            print("\nSearching for any element containing 'add'...")
            add_elements = driver.find_elements(By.XPATH, "//*[contains(translate(text(), 'ABCDEFGHIJKLMNOPQRSTUVWXYZ', 'abcdefghijklmnopqrstuvwxyz'), 'add')]")
            for i, elem in enumerate(add_elements[:5]):
                try:
                    tag = elem.tag_name
                    text = elem.text.strip()
                    href = elem.get_attribute("href") if elem.tag_name == "a" else "N/A"
                    print(f"  Element {i+1}: <{tag}> '{text}' href: {href}")
                except:
                    pass
            
            return False
        
        # Load flashcards and deck name from JSON
        flashcards, deck_name = load_flashcards()
        if not flashcards:
            print("No flashcards loaded. Exiting.")
            return False
        
        print(f"\n📚 Found {len(flashcards)} flashcards to add to deck '{deck_name}'. Starting batch creation...")
        
        # Select the deck BEFORE starting the flashcard loop
        print(f"\n🎯 Selecting deck: '{deck_name}'")
        deck_selected = select_deck(driver, deck_name)
        if deck_selected:
            print(f"✓ Deck '{deck_name}' selected successfully!")
        else:
            print("⚠️  Could not select deck, continuing with default deck...")
        
        # Cache the add button selector for speed
        add_button_selector = "//button[contains(@class, 'btn-primary') and contains(text(), 'Add')]"
        
        # Loop through all flashcards
        successful_adds = 0
        failed_adds = 0
        
        for i, card in enumerate(flashcards, 1):
            print(f"\n--- Adding Flashcard {i}/{len(flashcards)} ---")
            print(f"Front: {card['front']}")
            print(f"Back: {card['back']}")
            
            # Fill the flashcard fields
            if fill_flashcard_fields(driver, card['front'], card['back']):
                print("✓ Flashcard fields filled successfully!")
                
                # Minimal wait for DOM to update
                time.sleep(0.5)
                
                # Fast button clicking with JavaScript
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
                    
                    click_result = driver.execute_script(click_script)
                    if click_result:
                        print("✓ Add button clicked instantly with JavaScript!")
                        successful_adds += 1
                        
                        # Minimal wait to see if form clears
                        time.sleep(0.3)
                        
                        # Quick check if form is cleared (success indicator)
                        form_cleared = driver.execute_script("""
                        var fields = document.querySelectorAll("div[contenteditable='true']");
                        return fields.length >= 2 && !fields[0].textContent.trim() && !fields[1].textContent.trim();
                        """)
                        
                        if form_cleared:
                            print("✓ Form cleared - flashcard saved!")
                        else:
                            print("✓ Flashcard submitted (form may not clear immediately)")
                            
                    else:
                        print("⚠️  Add button not found with JavaScript, trying Selenium...")
                        # Fallback to Selenium method
                        try:
                            add_save_button = driver.find_element(By.XPATH, add_button_selector)
                            add_save_button.click()
                            print("✓ Add button clicked with Selenium!")
                            successful_adds += 1
                            time.sleep(0.5)
                        except Exception as e:
                            print(f"Failed to click add button: {e}")
                            failed_adds += 1
                            
                except Exception as e:
                    print(f"Error during button click: {e}")
                    failed_adds += 1
                
            else:
                print("Failed to fill flashcard fields.")
                failed_adds += 1
            
            # Minimal delay between flashcards - only if not the last one
            if i < len(flashcards):
                time.sleep(0.2)  # Reduced from 2 seconds to 0.2 seconds
        
        # Summary
        print(f"\n📊 Batch Creation Summary:")
        print(f"✅ Successfully added: {successful_adds} flashcards")
        print(f"❌ Failed to add: {failed_adds} flashcards")
        print(f"📈 Success rate: {(successful_adds/(successful_adds+failed_adds)*100):.1f}%")
            
    except Exception as e:
        print(f"An error occurred: {str(e)}")
        return False
        
    finally:
        if driver:
            print("Closing browser...")
            driver.quit()
    
    return True

def main():
    """Main function to run the automation."""
    print("Ankiweb.net Automation Script")
    print("=" * 40)
    
    success = navigate_and_click_button()
    
    if success:
        print("\n✅ Automation completed successfully!")
    else:
        print("\n❌ Automation failed. Please check the error messages above.")
        sys.exit(1)

if __name__ == "__main__":
    main()
