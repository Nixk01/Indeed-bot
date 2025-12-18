# 🤖 Indeed Smart Apply Bot

A Python-based automation tool designed to streamline the job application process on Indeed. Unlike fully autonomous bots that risk account bans, this tool uses a **"Smart Copilot"** approach: it automates the repetitive clicking for simple applications but pauses for human intervention when complex questions (like Cover Letters) are detected.

**⚠️ DISCLAIMER: This tool is for educational purposes only. Use it responsibly. Excessive automation can lead to IP bans or account flagging by Indeed.**

## 🚀 Features

* **Stealth Mode:** Uses `undetected_chromedriver` to bypass Cloudflare and CAPTCHA checks.
* **Linux/Ubuntu Optimized:** Includes specific flags (`--ozone-platform`, `--disable-gpu`) to prevent "Black Screen" issues on Linux systems.
* **Smart Safety Logic:**
    * **Auto-Apply:** Automatically clicks through standard "Easy Apply" flows.
    * **Human Handoff:** Pauses execution if a `<textarea>` (e.g., Cover Letter) is detected, allowing you to type manually before resuming.
* **Human-Like Behavior:** Implements randomized sleep timers to mimic natural browsing speed.

## 📋 Prerequisites

* **OS:** Linux (Ubuntu/Debian recommended), Windows, or macOS.
* **Browser:** Google Chrome (latest version).
* **Python:** Python 3.x (Tested on 3.10+).

## 🛠️ Installation

1.  **Clone the repository**
    ```bash
    git clone [https://github.com/yourusername/indeed-bot.git](https://github.com/yourusername/indeed-bot.git)
    cd indeed-bot
    ```

2.  **Create a Virtual Environment**
    ```bash
    python3 -m venv venv
    source venv/bin/activate  # On Windows: venv\Scripts\activate
    ```

3.  **Install Dependencies**
    ```bash
    pip install selenium undetected-chromedriver webdriver-manager setuptools
    ```

## ⚙️ Configuration

Open `bot.py` and modify the **Configuration** section at the top to match your target job search:

```python
# --- CONFIGURATION ---
JOB_SEARCH_URL = "[https://www.indeed.com/jobs?q=devops+engineer&l=remote&fromage=1](https://www.indeed.com/jobs?q=devops+engineer&l=remote&fromage=1)"