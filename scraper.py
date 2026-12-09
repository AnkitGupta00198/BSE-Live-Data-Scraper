import re
from urllib.parse import urlparse, unquote
from datetime import datetime, timezone, timedelta
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.support.ui import WebDriverWait
from selenium.common.exceptions import StaleElementReferenceException, TimeoutException

URL = 'https://www.bseindia.com/markets/equity/EQReports/mktwatchR.html?filter=gainer*all$all$'
ALIASES = [ ['security code','scrip code','symbol','security id','code','security code / symbol'], ['security name','company name','scrip name','company','security','name','scrip','long name','longname'], ['ltp','ltp (rs.)','ltp (rs)','last traded price','current price','last price','ltp (₹)'], ['% change','change (%)','% chg','%chg','percentage change','change %','%change'] ]
KEYS = ['Security Code / Symbol','Company Name','LTP','Percentage Change']

def norm(s):
    return ' '.join(s.lower().split())

def number(s):
    return float(s.replace(',','').replace('%','').replace('₹','').strip())

def valid_name(value, code):
    return bool(value and value != code and re.search(r'[A-Za-z]', value)
                and not re.fullmatch(r'(?:security|scrip|stock|company)\s*(?:code|name|details)?', value, re.I))

def company_name(cells, name_index, code):
    # Prefer visible company text, then descriptive DOM attributes.
    cell = cells[name_index]
    candidates = [cell.text.strip()]
    elements = [cell] + cell.find_elements(By.CSS_SELECTOR, 'a, span, [title], [aria-label]')
    for element in elements:
        candidates.append(element.text.strip())
        for attr in ('title', 'aria-label', 'data-original-title'):
            candidates.append((element.get_attribute(attr) or '').strip())
    # BSE stock links may carry the company name in the first path segment.
    for item in cells:
        for link in item.find_elements(By.TAG_NAME, 'a'):
            parts = urlparse(link.get_attribute('href') or '').path.strip('/').split('/')
            if len(parts) >= 4 and parts[0].lower() == 'stock-share-price' and parts[-1] == code:
                candidates.append(unquote(parts[1]).replace('-', ' ').replace('_', ' ').strip())
    for value in candidates:
        if valid_name(value, code):
            return value
    return None

def extract_table(driver):
    for table in driver.find_elements(By.TAG_NAME, 'table'):
        if not table.is_displayed():
            continue
        rows = table.find_elements(By.TAG_NAME, 'tr')
        for pos, row in enumerate(rows[:8]):
            headers = [norm(c.text) for c in row.find_elements(By.CSS_SELECTOR, 'th, td')]
            idx = [next((i for i,h in enumerate(headers) if h in aliases), None) for aliases in ALIASES]
            if any(i is None for i in idx[1:]):
                continue
            data = []
            for row in rows[pos+1:]:
                cells = row.find_elements(By.TAG_NAME, 'td')
                if len(cells) <= max(i for i in idx if i is not None):
                    continue
                code = cells[idx[0]].text.strip() if idx[0] is not None else ''
                company = None
                if not code:
                    for link in cells[idx[1]].find_elements(By.TAG_NAME, 'a'):
                        match = re.search(r'(?<!\d)([1-9]\d{5})(?!\d)', link.get_attribute('href') or '')
                        if match:
                            code = match.group(1)
                            break
                company = company_name(cells, idx[1], code)
                if not code or not company:
                    # Do not return a partial table or pretend a code is a name.
                    try:
                        number(cells[idx[2]].text)
                        number(cells[idx[3]].text)
                    except ValueError:
                        continue
                    return False
                try:
                    price, change = number(cells[idx[2]].text), number(cells[idx[3]].text)
                except ValueError:
                    continue
                data.append(dict(zip(KEYS, [code, company, price, change])))
            if data:
                unique = {r[KEYS[0]]:r for r in data}
                return sorted(unique.values(), key=lambda r:r[KEYS[3]], reverse=True)
    return False

def scrape_bse(headless=False):
    options = Options()
    if headless:
        options.add_argument('--headless')
    options.add_argument('--window-size=1400,1000')
    driver = webdriver.Chrome(options=options)
    try:
        driver.set_page_load_timeout(60)
        driver.get(URL)
        data = WebDriverWait(driver, 40, ignored_exceptions=(StaleElementReferenceException,)).until(extract_table)
        return {'data': data, 'count': len(data), 'updated_at': datetime.now(timezone(timedelta(hours=5,minutes=30))).strftime('%d %b %Y, %I:%M:%S %p IST')}
    except TimeoutException as exc:
        try:
            driver.save_screenshot('bse_error.png')
        except Exception:
            pass
        raise RuntimeError('BSE data not loaded. Inspect bse_error.png and actual table headings.') from exc
    finally:
        driver.quit()

if __name__ == '__main__':
    import pandas as pd
    print(pd.DataFrame(scrape_bse()['data']).to_string(index=False))
