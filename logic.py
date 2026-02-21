import os
import requests
import time
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from googletrans import Translator

def run_el_pais_task(driver):
    wait = WebDriverWait(driver, 15)
    
    driver.get("https://elpais.com")
    
    try:
        cookie_btn = wait.until(EC.element_to_be_clickable((By.ID, "didomi-notice-agree-button")))
        cookie_btn.click()
        print("Done with cookies.")
    except:
        print("No cookies found, moving on.")

    opinion_link = wait.until(EC.presence_of_element_located((By.LINK_TEXT, "Opinión")))
    
    driver.execute_script("arguments[0].click();", opinion_link)
    print("In Opinion section now.")

    articles = wait.until(EC.presence_of_all_elements_located((By.TAG_NAME, "article")))[:5]
    
    titles = []
    if not os.path.exists('images'): os.makedirs('images')

    for i, art in enumerate(articles):
        t_text = art.find_element(By.TAG_NAME, "h2").text
        titles.append(t_text)
        print(f"Got article {i+1}: {t_text}")

        try:
            img_tag = art.find_element(By.TAG_NAME, "img")
            link = img_tag.get_attribute("src")
            raw_data = requests.get(link).content
            with open(f"images/img_{i+1}.jpg", "wb") as f:
                f.write(raw_data)
        except:
            print(f"Skipping image for {i+1}")

    print("\nTranslating and Repeats")
    translator = Translator()
    
    all_words = []
    for t in titles:
        eng = translator.translate(t, src='es', dest='en').text
        print(f"Translated: {eng}")
        
        words = eng.lower().replace(".", "").replace(",", "").split()
        all_words.extend(words)

    counts = {}
    for w in all_words:
        if w in counts:
            counts[w] += 1
        else:
            counts[w] = 1

    print("\nWords appearing more than twice:")
    found = False
    for w, c in counts.items():
        if c > 2:
            print(f"{w}: {c}")
            found = True
    
    if not found:
        print("No repeats found today.")