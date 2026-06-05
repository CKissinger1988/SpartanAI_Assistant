import unittest
from unittest.mock import patch, MagicMock
from plugins.network import fetch_url_secure

class TestNetwork(unittest.TestCase):

    @patch('plugins.network.requests.get')
    def test_fetch_url_secure_with_tor(self, mock_get):
        # Setup mock to simulate Tor is running
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.headers = {'Content-Type': 'text/plain'}
        mock_response.text = "Success"
        mock_get.return_value = mock_response

        # Execute
        result = fetch_url_secure.invoke({"url": "http://example.com"})

        # Verify it attempted to use proxies
        self.assertIn("Success", result)
        # Should be called twice: once for test (no proxy), once for actual fetch (with proxy)
        self.assertEqual(mock_get.call_count, 2)
        args, kwargs = mock_get.call_args_list[1]
        self.assertIn('proxies', kwargs)
        self.assertEqual(kwargs['proxies']['http'], 'socks5h://127.0.0.1:9050')

    @patch('plugins.network.requests.get')
    def test_fetch_url_secure_without_tor(self, mock_get):
        import requests
        
        # We need the first call to fail (ConnectionError) and the second to succeed
        def mock_get_side_effect(url, *args, **kwargs):
            if "127.0.0.1:9050" in url:
                raise requests.exceptions.ConnectionError("Tor not running")
            mock_response = MagicMock()
            mock_response.status_code = 200
            mock_response.headers = {'Content-Type': 'text/plain'}
            mock_response.text = "Fallback Success"
            return mock_response
            
        mock_get.side_effect = mock_get_side_effect

        # Execute
        result = fetch_url_secure.invoke({"url": "http://example.com"})

        # Verify fallback logic
        self.assertIn("Fallback Success", result)
        self.assertEqual(mock_get.call_count, 2)
        args, kwargs = mock_get.call_args_list[1]
        self.assertNotIn('proxies', kwargs)

if __name__ == "__main__":
    unittest.main()
