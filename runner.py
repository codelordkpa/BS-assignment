import os
import threading
from selenium import webdriver
from dotenv import load_dotenv
from logic import run_el_pais_task

load_dotenv()
MY_USER = os.getenv("BS_USER")
MY_KEY = os.getenv("BS_KEY")
REMOTE_URL = "https://hub-cloud.browserstack.com/wd/hub"

# These are the 5 browsers
my_browsers = [
    {"browser": "Chrome", "os": "Windows", "os_version": "11"},
    {"browser": "Safari", "os": "OS X", "os_version": "Sonoma"},
    {"browser": "Firefox", "os": "Windows", "os_version": "10"},
    {"device": "iPhone 15", "os_version": "17", "real_mobile": "true"},
    {"device": "Google Pixel 8", "os_version": "14.0", "real_mobile": "true"}
]

def start_browserstack_test(config):
    options = webdriver.ChromeOptions()
    
    bs_stuff = {
        "userName": MY_USER,
        "accessKey": MY_KEY,
        "sessionName": f"Running on {config.get('browser') or config.get('device')}"
    }
    
    for k, v in config.items():
        options.set_capability(k, v)
    options.set_capability('bstack:options', bs_stuff)

    driver = webdriver.Remote(command_executor=REMOTE_URL, options=options)
    
    # try:
    #     run_el_pais_task(driver)
    # finally:
    #     driver.quit()
    try:
        run_el_pais_task(driver)
        driver.execute_script('browserstack_executor: {"action": "setSessionStatus", "arguments": {"status":"passed", "reason": "Scraping and translation completed successfully!"}}')
        
    except Exception as e:
        driver.execute_script(f'browserstack_executor: {{"action": "setSessionStatus", "arguments": {{"status":"failed", "reason": "{str(e)[:50]}"}}}}')
    finally:
        driver.quit()

if __name__ == "__main__":
    print("Starting 5 parallel threads")
    all_threads = []
    
    for b in my_browsers:
        t = threading.Thread(target=start_browserstack_test, args=(b,))
        all_threads.append(t)
        t.start()

    for t in all_threads:
        t.join()
