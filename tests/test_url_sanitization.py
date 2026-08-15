import pytest
from generate_report_html import sanitize_url

def test_sanitize_url_valid_http():
    assert sanitize_url("http://example.com") == "http://example.com"

def test_sanitize_url_valid_https():
    assert sanitize_url("https://example.com") == "https://example.com"

def test_sanitize_url_escaping():
    assert sanitize_url("https://example.com?q=<script>") == "https://example.com?q=&lt;script&gt;"

def test_sanitize_url_invalid_scheme():
    assert sanitize_url("javascript:alert(1)") == "#"

def test_sanitize_url_empty():
    assert sanitize_url("") == "#"
