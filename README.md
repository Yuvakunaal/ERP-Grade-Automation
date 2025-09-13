# CBIT ERP Marks Automation System

[![Python 3.8+](https://img.shields.io/badge/Python-3.8%2B-blue?style=for-the-badge&logo=python)](https://www.python.org/) [![Selenium](https://img.shields.io/badge/Selenium-WebDriver-green?style=for-the-badge&logo=selenium)](https://selenium-python.readthedocs.io/) [![EasyOCR](https://img.shields.io/badge/EasyOCR-Text%20Recognition-orange?style=for-the-badge)](https://github.com/JaidedAI/EasyOCR) [![OpenRouter AI](https://img.shields.io/badge/OpenRouter-AI%20Assistant-purple?style=for-the-badge)](https://openrouter.ai/) [![Gradio](https://img.shields.io/badge/Gradio-UI%20Framework-yellow?style=for-the-badge)](https://gradio.app/)

**CBIT ERP Marks Automation System** is a sophisticated tool that automatically extracts academic performance data from the CBIT ERP portal. It navigates the university's system, captures marks data, processes it with OCR and AI, and presents it in an interactive dashboard with visualizations and personalized student reports.

---

## 🚀 Features

- 🤖 **Automated ERP Navigation**: Fully automated login and navigation through CBIT's ERP system - [https://erp.cbit.org.in/]
- 📊 **Marks Extraction**: Captures semester-wise SGPA and CGPA data for multiple students
- 🔍 **OCR Processing**: Uses EasyOCR to extract text from screenshots of the marks portal
- 🤖 **AI-Powered Data Processing**: Leverages OpenRouter's AI to structure and interpret academic data
- 📈 **Interactive Visualizations**: Creates beautiful SGPA trend graphs using Plotly
- 📋 **Student Report Cards**: Generates personalized academic summaries with AI insights
- 🎯 **Multi-Student Support**: Processes multiple student credentials in a single run
- 🔒 **Secure Credential Handling**: Uses environment variables for sensitive data

---

## 🛠️ Technology Stack

- **Web Automation**: Selenium WebDriver with Chrome
- **OCR Processing**: EasyOCR for text extraction from images
- **AI Integration**: OpenRouter API with Mistral 7B Instruct model
- **Data Processing**: Pandas for data manipulation and analysis
- **Visualization**: Plotly for interactive graphs
- **UI Framework**: Gradio for web interface
- **Environment Management**: python-dotenv for configuration

---

## 📦 Installation & Setup

### Prerequisites

- Python 3.8 or higher
- Google Chrome browser
- ChromeDriver compatible with your Chrome version

### Clone and Install

```bash
git clone https://github.com/Yuvakunaal/ERP-Grade-Automation.git
cd ERP-Grade-Automation
pip install -r requirements.txt
```

### Environment Configuration

- Create a .env file with the following variables:

  ```env
  # Student credentials (comma-separated)
  STUDENT_IDS=160122771031,160122771059,160122771063
  STUDENT_PASSWORDS=password1,password2,password3

  # OpenRouter API Configuration
  OPENROUTER_API_KEY=your-openrouter-api-key-here
  ```

### 🔑 How to Get OpenRouter API Key

1. Go to [https://openrouter.ai/](https://openrouter.ai/).
2. Log in with your account.
3. Go to **Settings**.
4. Navigate to **Keys**.
5. Click on **Create Key**, give it a name.
6. Copy the generated key.
7. Paste it as the value of the `OPENROUTER_API_KEY` variable in your project (.env).

### Run the Application

```bash
python marks_main.py
```

**The application will**:

1. Launch automated browser sessions for each student
2. Navigate to the CBIT ERP portal and login
3. Extract marks data through OCR
4. Process the data with AI
5. Launch an interactive Gradio dashboard

# 🎯 How It Works

## Automated Navigation

- Logs into CBIT ERP portal using student credentials.
- Navigates through multiple menu layers to reach marks data.
- Captures screenshots at each step for debugging.

## Data Extraction

- Uses EasyOCR to extract text from marks screenshots.
- Processes raw text through OpenRouter AI to structure SGPA/CGPA data.
- Creates a comprehensive dataset of academic performance.

## Visualization & Reporting

- Generates interactive SGPA trend graphs for each student.
- Creates horizontal markdown tables of semester performance.
- Produces AI-generated personalized academic summaries.

## Output

- Creates `sgpa_results.md` with all student data in markdown format.
- Launches a Gradio web interface with three tabs:
  - **SGPA Table**: Complete dataset of all students' performance.
  - **SGPA Trends**: Interactive semester-wise performance graphs.
  - **Student Report Card**: Personalized reports with AI insights.

# 🛡️ Security Features

- **No Data Storage**: Credentials are only used during the session and not stored.
- **Environment Variables**: Sensitive data is stored in `.env` files, not in code.
- **Automatic Cleanup**: All screenshots are deleted after processing.
- **Browser Security**: Uses standard user agents and avoids suspicious patterns.

# ⚠️ Limitations

- **ERP Compatibility**: Dependent on CBIT's ERP structure remaining unchanged.
- **OCR Accuracy**: Text recognition depends on screenshot quality.
- **API Limits**: Subject to OpenRouter API rate limits.
- **Browser Requirements**: Requires compatible Chrome and ChromeDriver versions.

# 👨‍💻 Developer

Kunaal – Automator & AI Enthusiast |
**Built with ❤️ for CBIT students to easily track their academic performance.**

# 🙏 Acknowledgments

- CBIT for providing the ERP platform.
- OpenRouter for AI API access.
- Selenium and EasyOCR communities for excellent documentation.

> ⭐ If you find this project useful, please consider giving it a star on GitHub!
