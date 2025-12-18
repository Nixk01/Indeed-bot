import time
import random
import undetected_chromedriver as uc
from selenium.webdriver.common.by import By

# --- CONFIGURATION ---
# Change 'devops engineer' to your target role
JOB_SEARCH_URL = "https://www.indeed.com/jobs?q=devops+engineer&l=remote&fromage=1"
# ---------------------

def random_sleep(min_sec=2, max_sec=5):
    """Sleeps for a random amount of time to mimic human behavior."""
    time.sleep(random.uniform(min_sec, max_sec))

def init_driver():
    """Initializes the Chrome driver with Linux-specific fixes."""
    options = uc.ChromeOptions()
    
    # --- CRITICAL LINUX FIXES ---
    options.add_argument("--disable-gpu")                  # Disable hardware acceleration
    options.add_argument("--disable-dev-shm-usage")        # Prevent memory crashes
    options.add_argument("--no-sandbox")                   # Critical if running as Root
    
    # --- BLACK SCREEN / RENDERING FIXES ---
    # These force Chrome to use the standard X11 window system
    options.add_argument("--ozone-platform=x11") 
    options.add_argument("--disable-software-rasterizer")
    
    # Set a specific window size to force the renderer to wake up
    options.add_argument("--window-size=1920,1080")
    options.add_argument("--start-maximized")

    # Initialize the driver
    # version_main=None allows it to auto-detect your Chrome version
    print("[-] Initializing Browser...")
    driver = uc.Chrome(options=options, version_main=None)
    return driver

def handle_application(driver):
    """
    Attempts to click through the application pages.
    Returns: True if submitted, False if aborted/failed.
    """
    try:
        # Give the modal time to load
        time.sleep(3)
        
        # We will loop through up to 5 "pages" of the application
        for page in range(5):
            print(f"      [~] Handling Page {page + 1}...")
            
            # --- SAFETY CHECK: Complex Questions ---
            # If we see a text area (like 'Cover Letter'), we ABORT.
            # This prevents sending blank/garbage answers which gets you banned.
            text_areas = driver.find_elements(By.TAG_NAME, "textarea")
            if len(text_areas) > 0:
                print("\n" + "!"*50)
                print("      [!] COMPLEX QUESTION DETECTED (e.g. Cover Letter)")
                print("      [!] ACTION: Go to the browser, type your answer, and click 'Continue'.")
                print("      [!] THEN press ENTER here to let the bot take over again.")
                print("!"*50 + "\n")
                
                # The script waits here forever until you press Enter
                input("      [?] Press ENTER after you have manually clicked 'Continue'...")
                
                # After you press Enter, we assume you are on the next page, 
                # so we restart the loop to look for buttons again.
                time.sleep(2) 
                continue

            # --- SEARCH FOR BUTTONS ---
            # We look for "Submit", "Continue", or "Review"
            # Indeed changes IDs often, so we use flexible XPath to find buttons by text
            buttons = driver.find_elements(By.XPATH, "//button[contains(text(), 'Continue') or contains(text(), 'Submit') or contains(text(), 'Review') or contains(text(), 'Apply')]")
            
            if not buttons:
                # Fallback: Try CSS selectors if text search fails
                buttons = driver.find_elements(By.CSS_SELECTOR, ".ia-continueButton, .ia-submitButton")

            if buttons:
                # Find the most likely "Next" button (usually the last one on page)
                btn = buttons[-1]
                btn_text = btn.text.lower()
                
                # Scroll to it to make sure it's clickable
                driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", btn)
                time.sleep(1)
                
                try:
                    btn.click()
                    print(f"      [+] Clicked '{btn.text}'")
                except:
                    # Sometimes standard click fails, use JS click as backup
                    driver.execute_script("arguments[0].click();", btn)
                    print(f"      [+] Clicked '{btn.text}' (via JS)")
                
                # Check if we just submitted
                if "submit" in btn_text:
                    print("      [★] APPLICATION SUBMITTED!")
                    time.sleep(4) # Wait for 'Success' animation
                    return True
                
                # If just "Continue", wait for next page load
                random_sleep(2, 4)
            else:
                # If we are on page 1 and find no buttons, it might be a glitch
                print("      [?] No move-forward button found. Might be stuck.")
                return False

    except Exception as e:
        print(f"      [!] Error inside modal: {e}")
        return False
        
    return False

def main():
    driver = init_driver()
    
    try:
        # 1. Login Phase (Manual)
        print("[-] Opening Indeed Login page...")
        driver.get("https://secure.indeed.com/auth")
        
        print("\n" + "="*50)
        print("[!] ACTION REQUIRED: Log in manually in the browser.")
        print("[!] Solve any Cloudflare/Captchas.")
        print("[!] Once you see the Dashboard/Home, come back here.")
        print("="*50 + "\n")
        
        input("[?] Press ENTER here in the terminal once you are logged in...")

        # 2. Search Phase
        print(f"[-] Navigating to: {JOB_SEARCH_URL}")
        driver.get(JOB_SEARCH_URL)
        random_sleep(3, 6)

        # 3. Job Iteration
        # Note: Class names often change. 'resultContent' is common as of late 2025.
        job_cards = driver.find_elements(By.CLASS_NAME, "resultContent")
        print(f"[-] Found {len(job_cards)} jobs on this page.")

        for index, card in enumerate(job_cards):
            try:
                print(f"\n[-] Processing Job {index + 1}...")
                
                # Scroll to element to ensure it's clickable
                driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", card)
                random_sleep(1, 2)
                
                # Click the job card to load details in the right pane
                card.click()
                random_sleep(2, 4)

                # 4. Handle 'Easy Apply' Button
                try:
                    # Look for "Apply now" button (Indeed Apply)
                    apply_btn = driver.find_element(By.ID, "indeedApplyButton")
                    
                    print("   [+] Found 'Indeed Apply' button. Clicking...")
                    apply_btn.click()
                    
                    # --- SWITCH TO POPUP WINDOW/MODAL ---
                    original_window = driver.current_window_handle
                    time.sleep(3) # Wait for popup to fully render
                    
                    if len(driver.window_handles) > 1:
                        driver.switch_to.window(driver.window_handles[1])
                        
                        # --- RUN SMART APPLY LOGIC ---
                        success = handle_application(driver)
                        
                        if not success:
                            print("   [!] Application aborted or failed.")
                        
                        # Close the popup if it's still open
                        try:
                            if len(driver.window_handles) > 1:
                                driver.close()
                        except:
                            pass
                            
                        # Switch back to main window
                        driver.switch_to.window(original_window)
                    else:
                        print("   [!] Modal detected (iframe logic required). Skipping for safety.")

                except Exception as e:
                    # print(f"DEBUG: {e}") 
                    print("   [x] No 'Easy Apply' button found (likely 'Apply on Company Site'). Skipping.")

            except Exception as e:
                print(f"   [!] Error processing card: {e}")
                continue

    except KeyboardInterrupt:
        print("\n[!] Script stopped by user.")
    finally:
        try:
            driver.quit()
        except:
            pass

if __name__ == "__main__":
    main()