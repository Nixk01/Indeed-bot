from selenium import webdriver
from selenium.webdriver.common.by import By
import time
import random

# Setup Driver
driver = webdriver.Chrome() 
driver.get("https://www.indeed.com/jobs?q=devops+engineer&l=remote")

# Manual login pause
input("Press Enter after you have logged in and solved the Captcha...")

# Find 'Easy Apply' jobs
jobs = driver.find_elements(By.CLASS_NAME, "job_card_class")

for job in jobs:
    job.click()
    time.sleep(random.uniform(2, 5)) # Random sleep to mimic human
    try:
        apply_btn = driver.find_element(By.ID, "indeedApplyButton")
        apply_btn.click()
        # Handle subsequent modals...
    except:
        print("Not an Easy Apply job")