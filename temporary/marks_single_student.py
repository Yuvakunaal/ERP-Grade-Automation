import sys
import time
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.chrome.options import Options
from PIL import Image, ImageEnhance
import pytesseract
from getpass import getpass
import os
import requests
import pandas as pd
import re
import easyocr
from selenium.webdriver.common.action_chains import ActionChains
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from dotenv import load_dotenv
load_dotenv()

OPENROUTER_API_URL = "https://openrouter.ai/api/v1/chat/completions"
OPENROUTER_API_KEY = os.getenv('OPENROUTER_API_KEY')
OPENROUTER_MODEL = "mistralai/mistral-7b-instruct"

def prompt_credentials():
    print("Enter your CBIT ERP credentials:")
    student_id = "160122771063P"
    password = "160122771063P"
    return student_id, password

def selenium_login_and_navigate(student_id, password):
    options = Options()
    # options.add_argument('--headless')  # Uncomment for headless
    options.add_argument('--disable-gpu')
    options.add_argument('--no-sandbox')
    user_agent = (
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/122.0.0.0 Safari/537.36"
    )
    options.add_argument(f'user-agent={user_agent}')
    driver = webdriver.Chrome(options=options)
    driver.get("https://erp.cbit.org.in/")
    time.sleep(2)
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
    # Find and click the submit button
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
    # Step 3: Click the 'Overall Marks Result' link
    links = driver.find_elements(By.TAG_NAME, "a")
    marks_link = None
    for link in links:
        if "Overall Marks Result" in link.text:
            marks_link = link
            break
    if not marks_link:
        driver.quit()
        raise Exception("Could not find 'Overall Marks Result' link.")
    marks_link.click()
    time.sleep(3)
    return driver

def selenium_navigate_to_overall_result(student_id, password):
    options = Options()
    options.add_argument('--disable-gpu')
    options.add_argument('--no-sandbox')
    user_agent = (
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/122.0.0.0 Safari/537.36"
    )
    options.add_argument(f'user-agent={user_agent}')
    driver = webdriver.Chrome(options=options)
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
    step = 1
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

def scroll_and_screenshot(driver, out_dir="screenshots_fullpage"):
    if not os.path.exists(out_dir):
        os.makedirs(out_dir)
    screenshots = []
    scroll_height = driver.execute_script("return document.body.scrollHeight")
    viewport_height = driver.execute_script("return window.innerHeight")
    for y in range(0, scroll_height, viewport_height):
        driver.execute_script(f"window.scrollTo(0, {y});")
        time.sleep(1)
        filename = os.path.join(out_dir, f"screenshot_{y}.png")
        driver.save_screenshot(filename)
        screenshots.append(filename)
    return screenshots

def stitch_images(image_files, output_file="stitched_fullpage.png"):
    images = [Image.open(f) for f in image_files]
    total_height = sum(img.height for img in images)
    max_width = max(img.width for img in images)
    stitched = Image.new('RGB', (max_width, total_height))
    y_offset = 0
    for img in images:
        stitched.paste(img, (0, y_offset))
        y_offset += img.height
    stitched.save(output_file)
    return output_file

def crop_left_half(image_path, output_path="cropped_left.png"):
    image = Image.open(image_path)
    width, height = image.size
    left = 0
    top = 0
    right = int(width * 0.6)  # Crop to left 60%
    bottom = height
    cropped = image.crop((left, top, right, bottom))
    cropped.save(output_path)
    return output_path

def ocr_image_easyocr(image_path):
    reader = easyocr.Reader(['en'])
    result = reader.readtext(image_path, detail=0)
    return '\n'.join(result)

def extract_sem_cgpa(text):
    """
    Extracts semester-wise CGPA/SGPA from the OCR text.
    Returns a list of tuples: (semester, sgpa, cgpa)
    """
    sem_cgpa = []
    # Look for lines like 'SGPA: 9.50 CGPA:9.07' or similar
    for line in text.splitlines():
        match = re.search(r'(SGPA\s*[:=]\s*([\d.]+))?\s*CGPA\s*[:=]\s*([\d.]+)', line, re.IGNORECASE)
        if match:
            sgpa = match.group(2) if match.group(2) else None
            cgpa = match.group(3)
            # Try to find semester info in the line or previous line
            sem_match = re.search(r'(\d+)[A-Z]{0,3}\s*SEM', line, re.IGNORECASE)
            if not sem_match:
                # Try previous line
                idx = text.splitlines().index(line)
                if idx > 0:
                    prev_line = text.splitlines()[idx-1]
                    sem_match = re.search(r'(\d+)[A-Z]{0,3}\s*SEM', prev_line, re.IGNORECASE)
            sem = sem_match.group(0) if sem_match else "Unknown"
            sem_cgpa.append((sem, sgpa, cgpa))
    return sem_cgpa

def ocr_to_pandas_table(text):
    """
    Attempts to parse the OCR text into a pandas DataFrame for the main marks table.
    Returns the DataFrame or None if parsing fails.
    """
    # Heuristic: find the first line with 'S.No.' and treat as header
    lines = text.splitlines()
    header_idx = None
    for i, line in enumerate(lines):
        if 'S.No.' in line and 'Subject' in line:
            header_idx = i
            break
    if header_idx is None:
        return None
    header = [h.strip() for h in re.split(r'\s{2,}|\t|\|', lines[header_idx]) if h.strip()]
    # Collect rows until a line with 'SGPA' or 'CGPA' or empty line
    data = []
    for line in lines[header_idx+1:]:
        if 'SGPA' in line or 'CGPA' in line or not line.strip():
            break
        row = [c.strip() for c in re.split(r'\s{2,}|\t|\|', line) if c.strip()]
        if len(row) >= 3:  # At least S.No., Code, Subject
            data.append(row)
    if not data:
        return None
    # Pad rows to header length
    for row in data:
        while len(row) < len(header):
            row.append('')
    df = pd.DataFrame(data, columns=header)
    return df

def format_with_openrouter(raw_marks_text):
    prompt = (
        "Clean and format this messy marks data into a neat table with subject names, marks/grades, credits, and total if present:\n" + raw_marks_text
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

def extract_sem_cgpa_robust(text):
    """
    Extracts all semester-wise SGPA and CGPA values from OCR text, robust to OCR errors.
    Returns a pandas DataFrame with columns: SEM, SGPA, CGPA
    """
    import difflib
    sem_cgpa = []
    lines = text.splitlines()
    for i, line in enumerate(lines):
        # Replace common OCR mistakes
        clean_line = line.replace('O', '0').replace('o', '0')
        # Regex for SGPA/CGPA
        match = re.search(r'SGPA[:=]?\s*([\d\.]+)[^\d]+CGPA[:=]?\s*([\d\.]+)', clean_line, re.IGNORECASE)
        if match:
            sgpa = match.group(1)
            cgpa = match.group(2)
            # Try to find semester info in the line or previous lines
            sem = "Unknown"
            for j in range(i, max(i-3, -1), -1):
                sem_line = lines[j]
                sem_match = re.search(r'(\d+)[A-Z]{0,3}\s*SEM', sem_line, re.IGNORECASE)
                if sem_match:
                    sem = sem_match.group(0).replace('SEM', ' SEM').strip()
                    break
            sem_cgpa.append((sem, sgpa, cgpa))
    # Remove duplicates and keep order
    seen = set()
    final = []
    for row in sem_cgpa:
        key = tuple(row)
        if key not in seen:
            seen.add(key)
            final.append(row)
    df = pd.DataFrame(final, columns=["SEM", "SGPA", "CGPA"])
    return df

def extract_sem_cgpa_flexible(text):
    """
    Extracts all semester-wise SGPA and CGPA values from OCR text, even if they are on separate lines or have OCR errors.
    Returns a pandas DataFrame with columns: SEM, SGPA, CGPA
    """
    lines = [l.strip() for l in text.splitlines() if l.strip()]
    results = []
    for i, line in enumerate(lines):
        # Replace common OCR mistakes
        clean_line = line.replace('O', '0').replace('o', '0')
        # Case 1: Both SGPA and CGPA on the same line
        match = re.search(r'SGPA[:=]?\s*([\d\.]+)[^\d]+CGPA[:=]?\s*([\d\.]+)', clean_line, re.IGNORECASE)
        if match:
            sgpa, cgpa = match.group(1), match.group(2)
            sem = 'Unknown'
            for j in range(i, max(i-3, -1), -1):
                sem_match = re.search(r'(\d+)[A-Z]{0,3}\s*SEM', lines[j], re.IGNORECASE)
                if sem_match:
                    sem = sem_match.group(0).replace('SEM', ' SEM').strip()
                    break
            results.append((sem, sgpa, cgpa))
        # Case 2: SGPA and CGPA on separate lines
        elif 'SGPA' in clean_line:
            sgpa_match = re.search(r'SGPA[:=]?\s*([\d\.]+)', clean_line, re.IGNORECASE)
            cgpa_match = None
            # Look ahead for CGPA in the next 2 lines
            for k in range(1, 3):
                if i + k < len(lines):
                    next_line = lines[i + k].replace('O', '0').replace('o', '0')
                    cgpa_match = re.search(r'CGPA[:=]?\s*([\d\.]+)', next_line, re.IGNORECASE)
                    if cgpa_match:
                        break
            if sgpa_match and cgpa_match:
                sgpa, cgpa = sgpa_match.group(1), cgpa_match.group(1)
                sem = 'Unknown'
                for j in range(i, max(i-3, -1), -1):
                    sem_match = re.search(r'(\d+)[A-Z]{0,3}\s*SEM', lines[j], re.IGNORECASE)
                    if sem_match:
                        sem = sem_match.group(0).replace('SEM', ' SEM').strip()
                        break
                results.append((sem, sgpa, cgpa))
    df = pd.DataFrame(results, columns=["SEM", "SGPA", "CGPA"])
    return df

def extract_sem_cgpa_bulletproof(text):
    """
    Extracts all semester-wise SGPA and CGPA values from OCR text, even if they are on separate lines, have OCR errors, or are split. Pairs with the nearest preceding semester label.
    Returns a pandas DataFrame with columns: SEM, SGPA, CGPA
    """
    import re
    lines = [l.strip() for l in text.splitlines() if l.strip()]
    sem_labels = []
    sgpa_cgpa_pairs = []
    current_sem = None
    sem_counter = 1
    for i, line in enumerate(lines):
        # Fix common OCR errors
        clean_line = line.replace('O', '0').replace('o', '0').replace('l SEM', 'I SEM').replace('ll SEM', 'II SEM').replace('lll SEM', 'III SEM').replace('IV SEM', 'IV SEM').replace('V SEM', 'V SEM').replace('VI SEM', 'VI SEM')
        # Find semester label
        sem_match = re.search(r'([IVX]+)\s*SEM', clean_line, re.IGNORECASE)
        if sem_match:
            current_sem = sem_match.group(0).upper()
            sem_labels.append((i, current_sem))
        # Find SGPA and CGPA on the same line
        match = re.search(r'SGPA[:=]?\s*([\d\.]+)[^\d]+CGPA[:=]?\s*([\d\.]+)', clean_line, re.IGNORECASE)
        if match:
            sgpa, cgpa = match.group(1), match.group(2)
            # Find the nearest preceding semester label
            sem = current_sem if current_sem else f"SEM {sem_counter}"
            sgpa_cgpa_pairs.append((sem, sgpa, cgpa))
            sem_counter += 1
        # SGPA and CGPA on separate lines
        elif 'SGPA' in clean_line:
            sgpa_match = re.search(r'SGPA[:=]?\s*([\d\.]+)', clean_line, re.IGNORECASE)
            cgpa = None
            # Look ahead for CGPA in the next 2 lines
            for k in range(1, 3):
                if i + k < len(lines):
                    next_line = lines[i + k].replace('O', '0').replace('o', '0')
                    cgpa_match = re.search(r'CGPA[:=]?\s*([\d\.]+)', next_line, re.IGNORECASE)
                    if cgpa_match:
                        cgpa = cgpa_match.group(1)
                        break
            if sgpa_match and cgpa:
                sgpa = sgpa_match.group(1)
                sem = current_sem if current_sem else f"SEM {sem_counter}"
                sgpa_cgpa_pairs.append((sem, sgpa, cgpa))
                sem_counter += 1
    # Remove duplicates and keep order
    seen = set()
    final = []
    for row in sgpa_cgpa_pairs:
        key = tuple(row)
        if key not in seen:
            seen.add(key)
            final.append(row)
    df = pd.DataFrame(final, columns=["SEM", "SGPA", "CGPA"])
    return df

def screenshot_table(driver, table_xpath, output_path='overall_result_table.png'):
    element = driver.find_element(By.XPATH, table_xpath)
    location = element.location_once_scrolled_into_view
    size = element.size
    driver.save_screenshot('full_page.png')
    image = Image.open('full_page.png')
    left = int(location['x'])
    top = int(location['y'])
    right = left + int(size['width'])
    bottom = top + int(size['height'])
    table_image = image.crop((left, top, right, bottom))
    table_image.save(output_path)
    return output_path

def main():
    student_id, password = prompt_credentials()
    driver = selenium_navigate_to_overall_result(student_id, password)
    # Wait for the marks table to be present before taking the screenshot
    try:
        WebDriverWait(driver, 20).until(
            EC.presence_of_element_located((By.XPATH, '//table[contains(@class, "table") or contains(@id, "marks") or contains(., "SGPA") or contains(., "Subject")]'))
        )
        print("[INFO] Marks table detected, taking screenshot...")
    except Exception as e:
        print(f"[WARNING] Could not detect marks table before screenshot: {e}")
    screenshot_path = 'debug_marks_table.png'
    driver.save_screenshot(screenshot_path)
    driver.quit()  # Close the browser immediately after screenshot
    # OCR step
    if not os.path.exists(screenshot_path):
        # Try to use the last available debug_step_X.png
        for i in range(5, 0, -1):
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
        print(f"Deleted screenshot: {screenshot_path}")
    except Exception as e:
        print(f"[Warning] Could not delete screenshot: {e}")

if __name__ == "__main__":
    main() 