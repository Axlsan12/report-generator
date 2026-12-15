AUTOMATED WEEKLY PERFORMANCE REPORT GENERATOR - Lopez Axel
=============================================

1. OVERVIEW
-----------
This is a Python Command-Line Interface (CLI) tool built with an AI coding agent (Cline and Google Gemini) that automates the consolidation of daily work notes (.txt or .md files) into structured weekly performance reports in Markdown (.md) or Microsoft Word (.docx) format.

In financial and operational workflows, daily progress logs are often saved across separate text files. This tool reads all daily notes from a folder, sends them to the Gemini API using structured schemas, and generates an executive report automatically.


2. KEY FEATURES
---------------
- Multi-File Consolidation: Reads and merges all .txt and .md files inside a target folder (such as monday.txt through friday.txt).
- Structured Output: Uses Pydantic schemas to guarantee five consistent report sections: Executive Summary, Key Achievements, Performance Metrics, Blockers and Risks, and Next Steps.
- Dual Export Formats: Generates reports in Markdown (.md) or Microsoft Word (.docx).
- API Fallback Handling: Automatically switches between Gemini models if one model is busy (503 error) or reaches its daily free-tier limit (429 error).
- Configurable CLI: Uses argparse so users can customize the input folder, output folder, and file format.


3. PROJECT STRUCTURE
--------------------
Report/
  data/               - Sample daily work notes (monday.txt to friday.txt)
  output/             - Generated reports (weekly_report.md and weekly_report.docx)
  src/
    main.py           - Main Python CLI script
  .env.example        - Template for the API key configuration
  .gitignore          - Excludes .env and temporary cache files from Git
  presentation.pdf    - Project presentation slides
  requirements.txt    - List of required Python libraries
  README.md           - Project documentation


4. SETUP AND INSTALLATION
-------------------------
Prerequisites:
- Python 3.10 or higher installed.
- A Google Gemini API key from Google AI Studio.

Step 1: Clone the repository

Step 2: Install required libraries
  pip install -r requirements.txt

Step 3: Configure your API key
  - Copy .env.example and rename the copy to .env
  - Open .env and paste your actual key:
    GEMINI_API_KEY=your_actual_api_key_here

5. USAGE AND EXECUTION COMMANDS
-------------------------------
Run the script from the main Report directory using the terminal:

To generate a Markdown report:
  python src/main.py --input data --output output --format md

To generate a Microsoft Word (.docx) report:
  python src/main.py --input data --output output --format docx

Available CLI Arguments:
  --input   : Folder containing daily .txt or .md notes (default: data)
  --output  : Folder where the final report will be saved (default: output)
  --format  : Output format, either md or docx (default: md)


6. KEY PROMPTS AND PROBLEM-SOLVING PROCESS
------------------------------------------
During development, Cline (in VS Code) and prompt engineering techniques were used to build and debug the tool:

Prompt 1 - Initial Architecture and Delimiters:
"Act as a senior Python developer. Build a CLI tool in src/main.py using google-genai, python-dotenv, pydantic, and python-docx. Read all .txt and .md files from data/, enforce structured JSON output (executive_summary, key_achievements, performance_metrics, blockers_and_risks, next_steps), and place clear delimiters around raw notes so instructions and data are strictly separated."
- Result: Using custom delimiters (<<<NOTES>>>) prevented prompt injection and kept raw daily logs separated from system instructions, while Pydantic ensured reliable formatting.

Debugging and Resolutions:
- Authentication Setup: Fixed missing authentication headers in Cline by switching the API provider from OpenRouter to Google Gemini and storing the key safely in .env.
- PowerShell String Escaping: Triple-quoted strings caused syntax errors when Cline executed inline commands in Windows PowerShell. Resolved by writing modular code directly in src/main.py and using <<<NOTES>>> delimiters.
- API Model Availability (404, 429, and 503 Errors): Updated deprecated model names (gemini-2.5-flash) and implemented a fallback loop across multiple Gemini models so the script continues working even during high server demand.