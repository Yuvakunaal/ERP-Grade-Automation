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
import gradio as gr
import plotly.graph_objs as go

load_dotenv()

OPENROUTER_API_URL = "https://openrouter.ai/api/v1/chat/completions"
OPENROUTER_API_KEY = os.environ.get('OPENROUTER_API_KEY')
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
    driver.execute_script("document.body.style.zoom='75%'")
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
    driver.execute_script("document.body.style.zoom='75%'")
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
    driver.execute_script("document.body.style.zoom='75%'")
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
    driver.execute_script("document.body.style.zoom='75%'")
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
        driver.execute_script("document.body.style.zoom='75%'")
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
            driver.execute_script("document.body.style.zoom='75%'")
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
    ids = os.environ.get('STUDENT_IDS', '').split(',')
    passwords = os.environ.get('STUDENT_PASSWORDS', '').split(',')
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
    # Remove trailing 'P' for display in markdown, and rename ID to Roll
    df = pd.DataFrame([{**{'Roll': sid[:-1] if sid.endswith('P') else sid}, **{sem: all_results[sid].get(sem, '') for sem in all_sems}, 'CGPA': all_cgpas[sid]} for sid in all_results])
    df = df.set_index('Roll')
    print("\n===== FINAL SGPA TABLE =====\n")
    print(df.to_markdown())
    # Save as markdown file
    with open('sgpa_results.md', 'w') as f:
        f.write(df.to_markdown())
    print("\nMarkdown file 'sgpa_results.md' has been created with all data.\n")

    # For Gradio display: rename columns 1-6 to 'SEM-1', ..., 'SEM-6'
    sgpa_cols = ['1', '2', '3', '4', '5', '6']
    rename_dict = {col: f"SEM-{col}" for col in sgpa_cols}
    gradio_df = df.rename(columns=rename_dict).reset_index()

    # --- New: SGPA Trend Visualization ---
    def plot_sgpa_trend(roll):
        row = df.loc[roll]
        sems = [f"SEM-{i}" for i in range(1, 7)]
        sgpas = [float(row.get(str(i), 0) or 0) for i in range(1, 7)]
        # Only plot nonzero SGPA values
        x = [f"SEM-{i}" for i, v in enumerate(sgpas, 1) if v > 0]
        y = [v for v in sgpas if v > 0]
        fig = go.Figure()
        fig.add_trace(go.Scatter(x=x, y=y, mode='lines+markers', line=dict(color='#1f77b4', width=3), marker=dict(size=10)))
        fig.update_layout(
            title=f"SGPA Trend for Roll: {roll}",
            xaxis_title="Semester",
            yaxis_title="SGPA",
            yaxis=dict(range=[0, 10]),
            template="plotly_white",
            font=dict(family="Arial", size=16),
            margin=dict(l=40, r=40, t=60, b=40),
            height=400
        )
        return fig

    def sgpa_trend_tab(roll):
        if roll not in df.index:
            return go.Figure()
        return plot_sgpa_trend(roll)

    roll_choices = list(df.index)

    def show_table():
        return gradio_df

    # --- New: Student Report Card with LLM Summary ---
    def llm_student_summary(roll):
        row = df.loc[roll]
        sgpas = [row.get(str(i), '') for i in range(1, 7)]
        cgpa = row.get('CGPA', '')
        prompt = (
            f"Write a brief, encouraging summary of this student's academic performance. "
            f"Here are their semester-wise SGPA values: {sgpas}. "
            f"Their final CGPA is {cgpa}. "
            f"Highlight strengths, suggest improvements if needed, and keep the tone positive and supportive. Use markdown and emojis for a beautiful summary."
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
            return f"[Summary generation failed: {e}]"

    roll_choices = list(df.index)

    def student_horizontal_table(roll):
        row = df.loc[roll]
        sems = [str(i) for i in range(1, 7)]
        sgpas = [row.get(str(i), '') for i in range(1, 7)]
        # Horizontal HTML table for SGPA
        table_html = "<table style='border-collapse: collapse; width: 100%'>"
        table_html += "<tr>" + "".join([f"<th style='padding:6px; border:1px solid #ccc;'>SEM {i}</th>" for i in sems]) + "</tr>"
        table_html += "<tr>" + "".join([f"<td style='padding:6px; border:1px solid #ccc;'>{sgpa}</td>" for sgpa in sgpas]) + "</tr>"
        table_html += "</table>"
        # CGPA below
        cgpa = row.get('CGPA', '')
        cgpa_html = f"<div style='margin-top:10px; font-size:1.1em;'><b>CGPA = {cgpa}</b></div>"
        return table_html + cgpa_html

    def student_report_section(roll):
        table = student_horizontal_table(roll)
        summary = llm_student_summary(roll)
        return table, summary

    with gr.Blocks(title="CBIT ERP Results Dashboard") as demo:
        gr.Markdown("# 📊 CBIT ERP Results Dashboard\n---")
        with gr.Tab("SGPA Table"):
            gr.DataFrame(value=gradio_df, label="SGPA & CGPA Table", interactive=False)
        with gr.Tab("SGPA Trends"):
            gr.Markdown("### Select a Roll Number to view SGPA trend:")
            roll_input = gr.Dropdown(choices=roll_choices, label="Roll Number", value=roll_choices[0] if roll_choices else None)
            plot = gr.Plot(label="SGPA Trend")
            roll_input.change(fn=sgpa_trend_tab, inputs=roll_input, outputs=plot)
            plot.value = plot_sgpa_trend(roll_choices[0]) if roll_choices else None
        with gr.Tab("Student Report Card"):
            gr.Markdown("### Select a Roll Number to view the student report (horizontally):")
            roll_input2 = gr.Dropdown(choices=roll_choices, label="Roll Number", value=roll_choices[0] if roll_choices else None)
            table_html = gr.HTML()
            summary_md = gr.Markdown()
            def update_report(roll):
                table, summary = student_report_section(roll)
                return table, summary
            roll_input2.change(fn=update_report, inputs=roll_input2, outputs=[table_html, summary_md])
            # Initial values
            if roll_choices:
                initial_table, initial_summary = student_report_section(roll_choices[0])
                table_html.value = initial_table
                summary_md.value = initial_summary
    demo.launch(inbrowser=True, share=False)


if __name__ == "__main__":
    if sys.platform == 'darwin':
        print("[INFO] For best results, please install Google Chrome Canary from https://www.google.com/chrome/canary/ if you haven't already.")
    main() 