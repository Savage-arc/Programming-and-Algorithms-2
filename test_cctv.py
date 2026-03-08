import unittest
from unittest.mock import patch
import tkinter as tk
import shodan

from cctv import CCTVScraperApp


class TestCCTVScraper(unittest.TestCase):

    def setUp(self):
        self.root = tk.Tk()
        self.app = CCTVScraperApp(self.root)

    def tearDown(self):
        self.root.destroy()

    # 1 Test GUI title
    def test_gui_title(self):
        self.assertEqual(self.root.title(), "Advanced CCTV Scraper")

    # 2 Test text widget exists
    def test_output_text_exists(self):
        self.assertIsNotNone(self.app.output_text)

    # 3 Test start button exists
    def test_start_button_exists(self):
        self.assertIsNotNone(self.app.start_button)

    # 4 Test stop button exists
    def test_stop_button_exists(self):
        self.assertIsNotNone(self.app.stop_button)

    # 5 Test clear button exists
    def test_clear_button_exists(self):
        self.assertIsNotNone(self.app.clear_button)

    # 6 Test clear_output method
    def test_clear_output(self):
        self.app.output_text.insert("end", "test data")
        self.app.clear_output()
        text = self.app.output_text.get("1.0", "end").strip()
        self.assertEqual(text, "")

    # 7 Test stop_scraping
    def test_stop_scraping(self):
        self.app.running = True
        self.app.stop_scraping()
        self.assertFalse(self.app.running)

    # 8 Test start_scraping
    @patch("cctv.api")
    def test_start_scraping(self, mock_api):
        self.app.start_scraping()
        self.assertTrue(self.app.running)

    # 9 Test start button disabled
    @patch("cctv.api")
    def test_start_button_disabled(self, mock_api):
        self.app.start_scraping()
        self.assertEqual(self.app.start_button['state'], "disabled")

    # 10 Test thread creation
    @patch("cctv.api")
    def test_thread_created(self, mock_api):
        self.app.start_scraping()
        self.assertIsNotNone(self.app.thread)

    # 11 Test find_cameras with no results
    @patch("cctv.api.search")
    def test_find_cameras_no_results(self, mock_search):

        mock_search.return_value = {"matches": []}

        self.app.running = True
        self.app.find_cameras()

        text = self.app.output_text.get("1.0", "end")
        self.assertIn("No cameras found", text)

    # 12 Test find_cameras with results
    @patch("cctv.api.search")
    def test_find_cameras_results(self, mock_search):

        mock_search.return_value = {
            "matches": [
                {"ip_str": "192.168.1.10", "port": 80}
            ]
        }

        self.app.running = True
        self.app.find_cameras()

        text = self.app.output_text.get("1.0", "end")
        self.assertIn("http://192.168.1.10:80", text)

    # 13 Test API error
    @patch("cctv.api.search")
    @patch("tkinter.messagebox.showerror")
    def test_api_error(self, mock_error, mock_search):

        mock_search.side_effect = shodan.APIError("API error")

        self.app.running = True
        self.app.find_cameras()

        mock_error.assert_called()

    # 14 Test open browser
    @patch("webbrowser.open")
    def test_open_browser(self, mock_open):

        self.app.output_text.insert("1.0", "http://example.com")

        class Event:
            x = 1
            y = 1

        self.app.open_in_browser(Event())

        mock_open.assert_called()

    # 15 Test invalid URL warning
    @patch("tkinter.messagebox.showwarning")
    def test_invalid_url(self, mock_warning):

        self.app.output_text.insert("1.0", "invalidurl")

        class Event:
            x = 1
            y = 1

        self.app.open_in_browser(Event())

        mock_warning.assert_called()


if __name__ == "__main__":
    unittest.main()