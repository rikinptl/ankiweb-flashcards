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
    """Set up Chrome WebDriver with appropriate options."""
    chrome_options = Options()
    # Uncomment the next line if you want to run headless (without browser window)
    # chrome_options.add_argument("--headless")
    chrome_options.add_argument("--no-sandbox")
    chrome_options.add_argument("--disable-dev-shm-usage")
    chrome_options.add_argument("--disable-blink-features=AutomationControlled")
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
    """Load flashcards from JSON file."""
    try:
        with open('flashcards.json', 'r') as f:
            data = json.load(f)
            return data['flashcards']
    except FileNotFoundError:
        print("Error: flashcards.json not found!")
        return []
    except json.JSONDecodeError:
        print("Error: Invalid JSON in flashcards.json!")
        return []

def fill_flashcard_fields(driver, front_text, back_text):
    """Fill the front and back fields with the provided text."""
    try:
        # Find and fill the front field
        print(f"Filling front field with: '{front_text}'")
        front_field = driver.find_element(By.XPATH, "//div[@class='form-group row mt-2']//span[text()='Front']/following-sibling::div//div[@contenteditable='true']")
        front_field.clear()
        front_field.send_keys(front_text)
        print("✓ Front field filled")
        
        # Find and fill the back field
        print(f"Filling back field with: '{back_text}'")
        back_field = driver.find_element(By.XPATH, "//div[@class='form-group row mt-2']//span[text()='Back']/following-sibling::div//div[@contenteditable='true']")
        back_field.clear()
        back_field.send_keys(back_text)
        print("✓ Back field filled")
        
        return True
        
    except NoSuchElementException as e:
        print(f"Error finding flashcard fields: {e}")
        return False
    except Exception as e:
        print(f"Error filling flashcard fields: {e}")
        return False

def navigate_and_click_button():
    """Navigate to Ankiweb.net/decks and click the specified button, then add flashcards."""
    driver = None
    
    try:
        print("Setting up Chrome WebDriver...")
        driver = setup_driver()
        
        print("Navigating to https://ankiweb.net/decks...")
        driver.get("https://ankiweb.net/decks")
        
        # Wait for the page to load
        print("Waiting for page to load...")
        time.sleep(3)
        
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
            
            # Wait for login to complete
            print("Waiting for login to complete...")
            time.sleep(5)
            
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
            
            # Wait a moment to see the result
            time.sleep(2)
            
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
        
        # Try multiple ways to find the Add button
        add_button = None
        add_button_selectors = [
            "//a[@href='https://ankiuser.net:/add' and contains(text(), 'Add')]",
            "//a[contains(@href, 'add') and contains(text(), 'Add')]",
            "//a[contains(text(), 'Add')]",
            "//button[contains(text(), 'Add')]",
            "//*[contains(text(), 'Add')]"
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
                
                # Wait for the add page to load
                time.sleep(3)
                
            except Exception as e:
                print(f"Error clicking Add button: {e}")
                return False
        else:
            print("Error: Add button not found with any selector.")
            print("Available links on the page:")
            links = driver.find_elements(By.TAG_NAME, "a")
            for i, link in enumerate(links[:10]):  # Show first 10 links
                try:
                    href = link.get_attribute("href")
                    text = link.text.strip()
                    if text:
                        print(f"  Link {i+1}: '{text}' -> {href}")
                except:
                    pass
            return False
        
        # Load flashcards from JSON
        flashcards = load_flashcards()
        if not flashcards:
            print("No flashcards loaded. Exiting.")
            return False
        
        print(f"\n📚 Found {len(flashcards)} flashcards to add. Starting batch creation...")
        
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
                
                # Wait a moment to see the result
                time.sleep(2)
                
                # Look for the Add button to save the flashcard
                try:
                    print("Looking for the Add button to save the flashcard...")
                    add_button_selectors = [
                        "//button[@class='btn btn-primary btn-large mt-2' and contains(text(), 'Add')]",
                        "//button[contains(@class, 'btn-primary') and contains(text(), 'Add')]",
                        "//button[contains(text(), 'Add')]"
                    ]
                    
                    add_save_button = None
                    for selector in add_button_selectors:
                        try:
                            add_save_button = driver.find_element(By.XPATH, selector)
                            print(f"Add save button found using selector: {selector}")
                            break
                        except NoSuchElementException:
                            continue
                    
                    if add_save_button:
                        # Wait a moment for any validation to complete
                        time.sleep(1)
                        
                        # Check if button is disabled
                        is_disabled = add_save_button.get_attribute("disabled")
                        if is_disabled:
                            print("⚠️  Add button is disabled. Waiting for it to be enabled...")
                            # Wait up to 5 seconds for button to be enabled
                            try:
                                wait.until(lambda d: not add_save_button.get_attribute("disabled"))
                                print("✓ Add button is now enabled!")
                            except TimeoutException:
                                print("Add button remained disabled. Trying to click anyway...")
                        
                        # Try multiple ways to click the button
                        try:
                            print("Attempting to click the Add button...")
                            
                            # Method 1: Regular click
                            add_save_button.click()
                            print("✓ Add button clicked successfully!")
                            
                            # Wait to see if there's any response
                            time.sleep(3)
                            
                            # Check if we're still on the same page or if it redirected
                            current_url = driver.current_url
                            print(f"Current URL after clicking Add: {current_url}")
                            
                            # Check for success messages or errors
                            try:
                                success_messages = driver.find_elements(By.XPATH, "//*[contains(text(), 'success') or contains(text(), 'added') or contains(text(), 'created')]")
                                if success_messages:
                                    print("✓ Success message found!")
                                    for msg in success_messages:
                                        print(f"  Message: {msg.text}")
                                
                                error_messages = driver.find_elements(By.XPATH, "//*[contains(text(), 'error') or contains(text(), 'failed') or contains(text(), 'invalid')]")
                                if error_messages:
                                    print("⚠️  Error messages found:")
                                    for msg in error_messages:
                                        print(f"  Error: {msg.text}")
                            except:
                                pass
                            
                            # Check if the form fields are now empty (indicating successful submission)
                            try:
                                front_field = driver.find_element(By.XPATH, "//div[@class='form-group row mt-2']//span[text()='Front']/following-sibling::div//div[@contenteditable='true']")
                                back_field = driver.find_element(By.XPATH, "//div[@class='form-group row mt-2']//span[text()='Back']/following-sibling::div//div[@contenteditable='true']")
                                
                                front_text = front_field.text.strip()
                                back_text = back_field.text.strip()
                                
                                if not front_text and not back_text:
                                    print("✓ Form fields are empty - flashcard saved successfully!")
                                    successful_adds += 1
                                else:
                                    print(f"⚠️  Form fields still contain text - Front: '{front_text}', Back: '{back_text}'")
                                    failed_adds += 1
                            except:
                                successful_adds += 1  # Assume success if we can't check
                                
                        except Exception as click_error:
                            print(f"Regular click failed: {click_error}")
                            failed_adds += 1
                            
                            # Method 2: JavaScript click
                            try:
                                print("Trying JavaScript click...")
                                driver.execute_script("arguments[0].click();", add_save_button)
                                print("✓ Add button clicked with JavaScript!")
                                time.sleep(2)
                                successful_adds += 1
                            except Exception as js_error:
                                print(f"JavaScript click also failed: {js_error}")
                                failed_adds += 1
                                
                                # Method 3: Send Enter key
                                try:
                                    print("Trying Enter key...")
                                    add_save_button.send_keys(Keys.RETURN)
                                    print("✓ Enter key sent to Add button!")
                                    time.sleep(2)
                                    successful_adds += 1
                                except Exception as enter_error:
                                    print(f"Enter key also failed: {enter_error}")
                                    failed_adds += 1
                                    
                    else:
                        print("No Add save button found. Looking for alternative save buttons...")
                        save_buttons = driver.find_elements(By.XPATH, "//button[contains(text(), 'Save') or contains(text(), 'Submit')]")
                        if save_buttons:
                            save_button = save_buttons[0]
                            print("Found alternative save button, clicking...")
                            save_button.click()
                            print("✓ Flashcard saved!")
                            successful_adds += 1
                        else:
                            print("No save button found. Flashcard may be auto-saved.")
                            failed_adds += 1
                            
                except Exception as e:
                    print(f"Could not find/click save button: {e}")
                    failed_adds += 1
                
            else:
                print("Failed to fill flashcard fields.")
                failed_adds += 1
            
            # Add a small delay between flashcards to avoid overwhelming the server
            if i < len(flashcards):
                print("Waiting before adding next flashcard...")
                time.sleep(2)
        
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
