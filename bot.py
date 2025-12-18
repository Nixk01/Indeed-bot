import time
import random
import os
import tempfile
import undetected_chromedriver as uc  # <--- NEW IMPORT
from selenium.webdriver.common.by import By

# --- CONFIGURATION ---
JOB_SEARCH_URL = "https://www.indeed.com/jobs?q=devops+engineer&l=remote&fromage=1"

def random_sleep(min_sec=2, max_sec=5):
    time.sleep(random.uniform(min_sec, max_sec))

def init_driver():
    options = uc.ChromeOptions()
    
    # --- CRITICAL LINUX FIXES ---
    options.add_argument("--disable-gpu")                  # Disable hardware acceleration
    options.add_argument("--disable-dev-shm-usage")        # Prevent memory crashes
    options.add_argument("--no-sandbox")                   # Critical if running as Root
    
    # --- BLACK SCREEN / RENDERING FIXES ---
    # These force Chrome to use the standard X11 window system instead of Wayland
    options.add_argument("--ozone-platform=x11") 
    options.add_argument("--disable-software-rasterizer")
    
    # Set a specific window size to force the renderer to wake up
    options.add_argument("--window-size=1920,1080")
    options.add_argument("--start-maximized")

    # Initialize the driver
    # version_main=None allows it to auto-detect your Chrome version
    driver = uc.Chrome(options=options, version_main=None)
    
    return driver

def main():
    driver = init_driver()
    
    try:
        # 1. Login Phase (Manual)
        print("[-] Opening Indeed Login page...")
        driver.get("https://secure.indeed.com/auth")
        
        print("\n[!] IMPORTANT: Please log in manually in the browser window.")
        print("[!] The 'Verify you are human' check should now work.")
        input("[?] Press ENTER here in the terminal once you are logged in and on the dashboard...")

        # 2. Search Phase
        print(f"[-] Navigating to: {JOB_SEARCH_URL}")
        driver.get(JOB_SEARCH_URL)
        random_sleep(3, 6)

        # 3. Job Iteration
        # Note: Class names often change. Check these if 0 jobs are found.
        job_cards = driver.find_elements(By.CLASS_NAME, "resultContent")
        print(f"[-] Found {len(job_cards)} jobs on this page.")

        for index, card in enumerate(job_cards):
            try:
                print(f"\n[-] Processing Job {index + 1}...")
                driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", card)
                random_sleep(1, 2)
                card.click()
                random_sleep(2, 4)

                try:
                    # Look for Indeed Apply button
                    apply_btn = driver.find_element(By.ID, "indeedApplyButton")
                    print("   [+] Found 'Indeed Apply' button. Clicking...")
                    apply_btn.click()
                    random_sleep(2, 4)
                    
                    # Handle popup window
                    original_window = driver.current_window_handle
                    if len(driver.window_handles) > 1:
                        driver.switch_to.window(driver.window_handles[1])
                        print("   [!] Application form open. Closing for safety...")
                        driver.close()
                        driver.switch_to.window(original_window)
                    else:
                        print("   [!] Modal detected. Skipping.")

                except Exception:
                    print("   [x] No 'Easy Apply' button found.")

            except Exception as e:
                print(f"   [!] Error processing card: {e}")
                continue

    except KeyboardInterrupt:
        print("\n[!] Script stopped by user.")
    finally:
        # Only quit if driver exists
        try:
            driver.quit()
        except:
            pass

if __name__ == "__main__":
    main()