import os
import uuid
from pathlib import Path
import pytest
from selenium import webdriver
from selenium.webdriver.common.by import By

@pytest.fixture
def browser(request):
    options = webdriver.ChromeOptions()
    options.add_argument("--headless=new")
    options.add_argument("--window-size=1100,810")
    driver = webdriver.Chrome(options=options)
    driver.get(os.getenv("SITE","http://127.0.0.1:18029"))
    yield driver
    driver.quit()

def submit(driver, topic):
    driver.find_element(By.NAME, "topic").send_keys(topic)
    driver.find_element(By.TAG_NAME, "button").click()

def test_create_and_reload(browser):
    topic = "Lab access " + uuid.uuid4().hex[:6]
    submit(browser, topic)
    browser.refresh()
    assert topic in browser.find_element(By.TAG_NAME,"p").text
    browser.save_screenshot("results/ticket.png")

def test_blank(browser):
    submit(browser, "   ")
    assert "Enter a topic" in browser.find_element(By.TAG_NAME,"strong").text
    browser.save_screenshot("results/validation.png")
