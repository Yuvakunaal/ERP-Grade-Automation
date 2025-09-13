import time
import os
import sys
import requests
import pandas as pd
import easyocr
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.action_chains import ActionChains
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.service import Service
from dotenv import load_dotenv
load_dotenv()

OPENROUTER_API_URL = "https://openrouter.ai/api/v1/chat/completions"
OPENROUTER_API_KEY = os.getenv('OPENROUTER_API_KEY')
OPENROUTER_MODEL = "mistralai/mistral-7b-instruct"

def selenium_navigate_to_overall_result(student_id, password):
    options = Options()
    # Do NOT use headless mode, keep browser visible
    # options.add_argument('--headless')
    options.add_argument('--disable-gpu')
    options.add_argument('--no-sandbox')
    user_agent = (
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/122.0.0.0 Safari/537.36"
    )
    options.add_argument(f'user-agent={user_agent}')
    options.binary_location = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
    driver = webdriver.Chrome(options=options, service=Service())
    try:
        driver.maximize_window()
    except Exception:
        pass
    driver.get("https://erp.cbit.org.in/")
    if sys.platform == 'darwin':
        time.sleep(1)
        os.system('''osascript -e 'tell application "System Events"
    tell application process "Google Chrome"
        set frontmost to true
        try
            click (first button of first window whose subrole is "AXFullScreenButton")
        end try
    end tell
end tell'
''')
        time.sleep(1)
    step = 1
    driver.save_screenshot(f'debug_step_{step}.png')
    print(f"Step {step}: {driver.current_url} - {driver.title}")
    step += 1
    # Step 1: Enter student ID and submit
    user_input = None
    for name in ["username", "userid", "studentid", "txtUserName"]:
        try:
            user_input = driver.find_element(By.NAME, name)
            break
        except:
            continue
    if not user_input:
        user_input = driver.find_element(By.XPATH, '//input[@type="text"]')
    user_input.clear()
    for char in student_id:
        user_input.send_keys(char)
        time.sleep(0.1)
    submit_btn = None
    for btn in driver.find_elements(By.TAG_NAME, "input"):
        if btn.get_attribute("type") in ["submit", "button"]:
            submit_btn = btn
            break
    if submit_btn:
        submit_btn.click()
    else:
        user_input.send_keys(Keys.RETURN)
    time.sleep(2)
    driver.save_screenshot(f'debug_step_{step}.png')
    print(f"Step {step}: {driver.current_url} - {driver.title}")
    step += 1
    # Step 2: Enter password and submit
    pass_input = None
    for name in ["password", "txtPassword", "pass"]:
        try:
            pass_input = driver.find_element(By.NAME, name)
            break
        except:
            continue
    if not pass_input:
        pass_input = driver.find_element(By.XPATH, '//input[@type="password"]')
    pass_input.clear()
    for char in password:
        pass_input.send_keys(char)
        time.sleep(0.1)
    pass_submit_btn = None
    for btn in driver.find_elements(By.TAG_NAME, "input"):
        if btn.get_attribute("type") in ["submit", "button"]:
            pass_submit_btn = btn
            break
    if pass_submit_btn:
        pass_submit_btn.click()
    else:
        pass_input.send_keys(Keys.RETURN)
    time.sleep(3)
    driver.save_screenshot(f'debug_step_{step}.png')
    print(f"Step {step}: {driver.current_url} - {driver.title}")
    step += 1
    # Step 3: Robustly click 'Student Dashboard' link (partial, case-insensitive match), fallback to 'Overall Marks Result'
    dashboard_clicked = False
    try:
        links = driver.find_elements(By.TAG_NAME, "a")
        for link in links:
            text = link.text.strip().lower()
            if "student dash" in text:
                WebDriverWait(driver, 10).until(EC.element_to_be_clickable(link))
                driver.execute_script("arguments[0].scrollIntoView();", link)
                try:
                    link.click()
                except Exception:
                    driver.execute_script("arguments[0].click();", link)
                time.sleep(2)
                dashboard_clicked = True
                break
    except Exception as e:
        print(f"[Dashboard click error: {e}]")
    if not dashboard_clicked:
        try:
            links = driver.find_elements(By.TAG_NAME, "a")
            for link in links:
                text = link.text.strip().lower()
                if "overall marks result" in text:
                    WebDriverWait(driver, 10).until(EC.element_to_be_clickable(link))
                    driver.execute_script("arguments[0].scrollIntoView();", link)
                    try:
                        link.click()
                    except Exception:
                        driver.execute_script("arguments[0].click();", link)
                    time.sleep(2)
                    dashboard_clicked = True
                    break
        except Exception as e:
            print(f"[Marks Result click error: {e}")
    driver.save_screenshot(f'debug_step_{step}.png')
    print(f"Step {step}: {driver.current_url} - {driver.title}")
    step += 1
    if not dashboard_clicked:
        print("[ERROR] Could not click either Student Dashboard or Overall Marks Result link. Navigation failed.")
        print("[DEBUG] All link texts on page:")
        for link in driver.find_elements(By.TAG_NAME, "a"):
            print(f"- {link.text.strip()}")
        driver.quit()
        raise RuntimeError("Navigation failed: Could not click required link.")
    # Step 4: Hover over Examination Cell, then Marks Details, then click Overall Result using provided XPaths
    exam_cell_clicked = False
    try:
        actions = ActionChains(driver)
        exam_cell_btn = driver.find_element(By.XPATH, '//*[@id="cssmenustu"]/ul/li[3]/button')
        driver.execute_script("arguments[0].scrollIntoView();", exam_cell_btn)
        marks_details_btn = driver.find_element(By.XPATH, '//*[@id="ctl00_cpHeader_ucStud_LinkButton2"]')
        driver.execute_script("arguments[0].scrollIntoView();", marks_details_btn)
        overall_result_btn = driver.find_element(By.XPATH, '//*[@id="ctl00_cpHeader_ucStud_lnkOverallResult"]')
        driver.execute_script("arguments[0].scrollIntoView();", overall_result_btn)
        actions.move_to_element(exam_cell_btn).pause(1)
        actions.move_to_element(marks_details_btn).pause(1)
        actions.move_to_element(overall_result_btn).pause(0.5).click(overall_result_btn).perform()
        time.sleep(3)
        driver.save_screenshot(f'debug_step_{step}.png')
        print(f"Step {step}: Hovered and clicked Overall Result by XPath")
        step += 1
        exam_cell_clicked = True
    except Exception as e:
        print(f"[Exam Cell/Marks Details/Overall Result hover/click error: {e}]")
    if not exam_cell_clicked:
        try:
            actions = ActionChains(driver)
            exam_cell = driver.find_element(By.LINK_TEXT, "Examination Cell")
            driver.execute_script("arguments[0].scrollIntoView();", exam_cell)
            marks_details = driver.find_element(By.LINK_TEXT, "Marks Details")
            driver.execute_script("arguments[0].scrollIntoView();", marks_details)
            overall_result = driver.find_element(By.LINK_TEXT, "Overall Result")
            driver.execute_script("arguments[0].scrollIntoView();", overall_result)
            actions.move_to_element(exam_cell).pause(2)
            actions.move_to_element(marks_details).pause(2)
            actions.move_to_element(overall_result).pause(1).click(overall_result).perform()
            time.sleep(3)
            driver.save_screenshot(f'debug_step_{step}.png')
            print(f"Step {step}: Used ActionChains for menu navigation")
            step += 1
        except Exception as e:
            print(f"[Navigation error: {e}] (Check debug_step_{step}.png)")
    return driver

def ocr_image_easyocr(image_path):
    reader = easyocr.Reader(['en'])
    result = reader.readtext(image_path, detail=0)
    return '\n'.join(result)

def format_sgpa_cgpa_with_openrouter(raw_marks_text):
    prompt = (
        "Extract ONLY the semester-wise SGPA and CGPA values from this marks data. "
        "Return a neat table with columns: SEM | SGPA | CGPA. "
        "Include all semesters present.\n" + raw_marks_text
    )
    headers = {
        "Authorization": f"Bearer {OPENROUTER_API_KEY}",
        "Content-Type": "application/json"
    }
    data = {
        "model": OPENROUTER_MODEL,
        "messages": [
            {"role": "user", "content": prompt}
        ]
    }
    try:
        resp = requests.post(OPENROUTER_API_URL, headers=headers, json=data)
        resp.raise_for_status()
        result = resp.json()
        return result["choices"][0]["message"]["content"]
    except Exception as e:
        return f"[Formatting failed: {e}]\nRaw data:\n{raw_marks_text}"

def main():
    ids = ["160122771031P","160122771059P","160122771041P", "160122771063P","160122771043P"]
    passwords = ["160122771031P","160122771059P","160122771041P", "160122771063P","160122771043P"]
    all_results = {}
    all_cgpas = {}
    for idx, (student_id, password) in enumerate(zip(ids, passwords), 1):
        print(f"\n===== Processing Student {idx}: {student_id} =====\n")
        driver = selenium_navigate_to_overall_result(str(student_id), str(password))
        # Wait for the marks table to be present before taking the screenshot
        try:
            WebDriverWait(driver, 20).until(
                EC.presence_of_element_located((By.XPATH, '//table[contains(@class, "table") or contains(@id, "marks") or contains(., "SGPA") or contains(., "Subject")]'))
            )
            print("[INFO] Marks table detected, taking screenshot...")
        except Exception as e:
            print(f"[WARNING] Could not detect marks table before screenshot: {e}")
        step = 5
        screenshot_path = f'debug_step_{step}.png'
        driver.save_screenshot(screenshot_path)
        driver.quit()  # Close the browser immediately after screenshot
        # OCR step
        if not os.path.exists(screenshot_path):
            # Try to use the last available debug_step_X.png
            for i in range(4, 0, -1):
                alt_path = f'debug_step_{i}.png'
                if os.path.exists(alt_path):
                    screenshot_path = alt_path
                    print(f"[INFO] Using {alt_path} for OCR instead.")
                    break
            else:
                raise FileNotFoundError("No suitable screenshot found for OCR.")
        ocr_text = ocr_image_easyocr(screenshot_path)
        print("\n===== OCR EXTRACTED TEXT =====\n")
        print(ocr_text)
        print("\n=============================\n")
        print("\nSending extracted text to OpenRouter LLM for SGPA/CGPA table...\n")
        llm_table = format_sgpa_cgpa_with_openrouter(ocr_text)
        print("\n===== SGPA | CGPA TABLE (LLM) =====\n")
        print(llm_table)
        print("\n==========================\n")
        try:
            os.remove(screenshot_path)
            for i in range(4, 0, -1):
                alt_path = f'debug_step_{i}.png'
                if os.path.exists(alt_path):
                    os.remove(alt_path)
            print(f"Deleted screenshots")
        except Exception as e:
            print(f"[Warning] Could not delete screenshot: {e}")
        # Parse the LLM table into a dict: {semester: sgpa}, normalize to Arabic numerals, and get last CGPA
        def normalize_sem_key(key):
            roman_map = {
                'I': '1', 'II': '2', 'III': '3', 'IV': '4', 'V': '5', 'VI': '6',
                '1': '1', '2': '2', '3': '3', '4': '4', '5': '5', '6': '6'
            }
            key = str(key).strip().upper()
            for noise in ['SEMESTER', 'SEM', 'SEM.', 'SEM-', 'SEM:', 'SEM ']:
                key = key.replace(noise, '')
            key = key.strip()
            return roman_map.get(key, None)
        sem_sgpa = {}
        last_cgpa = ''
        lines = [l for l in llm_table.splitlines() if l.strip() and '|' in l]
        for line in lines:
            parts = [p.strip() for p in line.strip('|').split('|')]
            if len(parts) >= 3:
                sem_label = normalize_sem_key(parts[0])
                sgpa = parts[1]
                cgpa = parts[2]
                if sem_label in {'1', '2', '3', '4', '5', '6'}:
                    sem_sgpa[sem_label] = sgpa
                if cgpa and cgpa.replace('.', '', 1).isdigit():
                    last_cgpa = cgpa
        print(f"Student {student_id} parsed semesters: {sem_sgpa}, CGPA: {last_cgpa}")  # Debug
        all_results[str(student_id)] = sem_sgpa
        all_cgpas[str(student_id)] = last_cgpa
    print("\n[DEBUG] All results:", all_results)  # Debug
    # Build final DataFrame
    def sem_sort_key(x):
        try:
            return (0, int(x))
        except (ValueError, TypeError):
            return (1, str(x))
    all_sems = sorted({str(sem) for d in all_results.values() for sem in d.keys()}, key=sem_sort_key)
    df = pd.DataFrame([{**{'ID': sid}, **{sem: all_results[sid].get(sem, '') for sem in all_sems}, 'CGPA': all_cgpas[sid]} for sid in all_results])
    df = df.set_index('ID')
    print("\n===== FINAL SGPA TABLE =====\n")
    print(df.to_markdown())
    # Save as markdown file
    with open('sgpa_results.md', 'w') as f:
        f.write(df.to_markdown())
    print("\nMarkdown file 'sgpa_results.md' has been created with all data.\n")

if __name__ == "__main__":
    if sys.platform == 'darwin':
        print("[INFO] For best results, please install Google Chrome Canary from https://www.google.com/chrome/canary/ if you haven't already.")
    main() 