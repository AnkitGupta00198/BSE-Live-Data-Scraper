import unittest
from unittest.mock import patch
import app
from scraper import number

class Tests(unittest.TestCase):
    def setUp(self):
        app.cache.update(result=None,time=0)
        self.client=app.app.test_client()
    def test_number(self):
        self.assertEqual(number('1,234.50'),1234.5)
        self.assertEqual(number('5.25%'),5.25)
    def test_home(self):
        self.assertEqual(self.client.get('/').status_code,200)
    def test_api_cache(self):
        sample={'data':[{'Security Code / Symbol':'TEST','Company Name':'Synthetic test','LTP':10.0,'Percentage Change':2.0}],'count':1,'updated_at':'TEST ONLY'}
        with patch('app.scrape_bse',return_value=sample) as mock:
            self.assertEqual(self.client.get('/api/gainers').json['status'],'success')
            self.assertTrue(self.client.get('/api/gainers').json['cached'])
            mock.assert_called_once()
    def test_error(self):
        with patch('app.scrape_bse',side_effect=RuntimeError('Synthetic failure')):
            self.assertEqual(self.client.get('/api/gainers').status_code,503)

if __name__=='__main__': unittest.main()
