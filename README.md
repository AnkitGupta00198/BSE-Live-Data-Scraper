# BSE India Live Data Scraper

Project 1 of the AI Engineer candidate assignment. Direct Selenium DOM extraction of BSE equity Top Gainers, Flask JSON endpoint and responsive HTML/CSS frontend. No financial data wrappers.

## Windows / Jupyter setup
1. Extract the ZIP (right-click, Extract All). Install Google Chrome if missing from https://www.google.com/chrome/.
2. Open Jupyter Notebook, navigate to the extracted BSE_Project_1 folder, and open Start_Here.ipynb.
3. Run cells individually with Shift+Enter. Install dependencies first, then restart the kernel if needed.
4. Run the browser diagnostic and scraper test. Verify all four columns against the BSE page before submission.
5. Run the Flask cell and open http://127.0.0.1:5000 in a separate tab. Keep the cell running. To stop, use Kernel > Interrupt.

Alternative terminal commands: `python -m pip install -r requirements.txt`, then `python app.py`.

## Design
Selenium waits for rows with matching headers and valid numeric fields. Security codes are read from a dedicated column or a company hyperlink where available. Flask caches successful results for 60 seconds and labels stale data on failure. The frontend supports search and refresh. The timestamp is retrieval time, not exchange trade time.

## Limitations
Live BSE DOM/access has not been verified in the packaging environment. Headers or link structure may require adjustment using notebook diagnostics. Data may reflect the last trading session outside market hours. Respect website access policies; do not bypass restrictions. Local tests use synthetic data only. No sample stock data is served in production.
