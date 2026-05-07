from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait
from selenium.common.exceptions import TimeoutException,ElementNotInteractableException,NoSuchElementException
import time
import os

def set_driver():
    options = Options()
    options = webdriver.ChromeOptions()
    options.add_experimental_option("excludeSwitches", ["enable-automation"])
    options.add_experimental_option("useAutomationExtension", False)
    ua = "Mozilla/5.0 (Windows Nt 10.0; Win64; x64)AppleWebKit/537.36 (KHTML, like Gecko) Chrome/121.0.0.0 Safari/537.36"
    options.add_argument(f"user-agent={ua}")

    options.add_argument("--disable-blink-features=AutomationControlled") 
    driver = webdriver.Chrome(options=options)
    driver.implicitly_wait(10)
    return driver

def create_folder(folder_name):
    folder_name = "manga_images"
    if not os.path.exists(folder_name):
        os.makedirs(folder_name)
        print(f"已建立資料夾: {folder_name}")
    return folder_name

def scrape_manga(url):
    driver = set_driver()
    folder = create_folder("manga_comic")

    try:
        driver.get(url)
        print(f"[*] 進入頁面: {driver.title}")
        button = driver.find_element(By.CSS_SELECTOR, 'button.open-viewer.book-begin.ga')
        button.click()
        WebDriverWait(driver, 10).until(lambda d: len(d.window_handles) > 1)
        driver.switch_to.window(driver.window_handles[-1])
        Read_now = WebDriverWait(driver, 10).until(EC.element_to_be_clickable((By.PARTIAL_LINK_TEXT, 'すぐに読む')))
        Read_now.click()
        wait = WebDriverWait(driver, 10)
        page_count = 0
        while True:

            images = driver.find_elements(By.CSS_SELECTOR, 'div.page_image img.image')

            for img in images:
                try:
                    if img.is_displayed():
                        save_path = os.path.join(folder, f"page_{page_count:03d}.png")

                        img.screenshot(save_path)

                        print(f"成功擷取頁面並儲存為: {save_path}")

                        page_count +=1
                except:
                    continue


            try:

                next_btn = wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, 'div.flip.flip-left')))

                next_btn.click()

                time.sleep(2)

            except TimeoutException:
                print("【系統提示】找不到下一頁按鈕，已達最後一頁，結束爬取迴圈。")
                break
    except Exception as e:
        print(f"錯誤:{e}")
    finally:
        print("關閉瀏覽器")
        driver.quit()

if __name__ == "__main__":
    TARGET_URL = "https://www.mangaz.com/book/detail/157901"
    scrape_manga(TARGET_URL)