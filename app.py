from flask import Flask, render_template, jsonify
from threading import Lock
import time
from scraper import scrape_bse

app = Flask(__name__)
cache = {'result': None, 'time': 0}
lock = Lock()

@app.route('/')
def home():
    return render_template('index.html')

@app.route('/api/gainers')
def gainers():
    with lock:
        if cache['result'] and time.monotonic()-cache['time'] < 60:
            return jsonify(**cache['result'], status='success', cached=True)
        try:
            result = scrape_bse()
            cache.update(result=result, time=time.monotonic())
            return jsonify(**result, status='success', cached=False)
        except Exception:
            app.logger.exception('Scrape failed')
            if cache['result']:
                return jsonify(**cache['result'], status='stale', message='Refresh failed; showing previously retrieved data.')
            return jsonify(status='error', message='Unable to retrieve BSE data. Check notebook logs and website access.'), 503

if __name__ == '__main__':
    app.run(host='127.0.0.1', port=5000, debug=False, use_reloader=False)
