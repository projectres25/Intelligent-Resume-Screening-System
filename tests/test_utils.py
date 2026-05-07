import pytest
from src.utils.text_utils import clean_text, extract_contact_info

def test_clean_text():
    assert clean_text("Hello, World!") == "hello world"
    assert clean_text("Test@123") == "test 123"

def test_extract_contact_info():
    text = "Contact me at john@example.com or 123-456-7890"
    info = extract_contact_info(text)
    assert info['email'] == "john@example.com"
    assert "123" in info['phone']
