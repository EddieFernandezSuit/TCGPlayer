from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support.ui import Select
from selenium import webdriver
import subprocess
import json
import urllib.request
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.by import By
from selenium.common.exceptions import (
    ElementClickInterceptedException,
    ElementNotInteractableException,
    StaleElementReferenceException,
)
# from varnam import nameof
import time


def type_name(error):
    return type(error).__name__ if error else 'Error'
# example
# commands = [
#     ['go', BECU_URL],
#     ['fill', USER_ID_INPUT_XPATH, user_id],
#     ['fill', PASSWORD_INPUT_XPATH, password],
#     ['click', LOGIN_BUTTON_XPATH],
#     ['click', CREDIT_CARD_ACCOUNT_XPATH],
#     ['select', DOWNLOAD_TYPE_DROPDOWN_XPATH, 3],
#     ['click', DOWNLOAD_BUTTON_XPATH],
#     ['wait', 20],
# ]
def _debugger_is_up(port: int = 9222) -> bool:
    try:
        with urllib.request.urlopen(f'http://localhost:{port}/json/version', timeout=1) as r:
            json.load(r)
        return True
    except Exception:
        return False


class NewAutoWeb(webdriver.Chrome):
    def __init__(self, commands=None, isOption = True) -> None:
        # if not _debugger_is_up():
        subprocess.Popen('"C:\Program Files\Google\Chrome\Application\chrome.exe" --remote-debugging-port=9222 --user-data-dir="C:\selenium\ChromeProfile"', shell=True)
            # for _ in range(50):
            #     if _debugger_is_up():
            #         break
            #     time.sleep(0.2)
        options = Options()
        options.add_experimental_option("debuggerAddress", "localhost:9222")
        options.add_argument("--disable-notifications")
        super().__init__(options=options, service=None, keep_alive=True)
        self.wait_time = 10
        # self.switch_to.new_window('tab')
        self.switch_to.window(self.window_handles[0])
        if commands:
            self.execute_commands(commands)

    def find(self, identifier, type=By.XPATH):
        try:
            return WebDriverWait(self, self.wait_time).until(EC.presence_of_element_located((type, identifier)))
        except Exception as e:
            print(f"Coulnt find {identifier}: {e}")
            identifier = input('Enter Correct Identifier: ')
            return WebDriverWait(self, self.wait_time).until(EC.presence_of_element_located((type, identifier)))
        # return WebDriverWait(self, self.wait_time).until(EC.element_to_be_clickable((type, identifier)))
    
    def finds(self, identifier, type=By.XPATH):
        return WebDriverWait(self, self.wait_time).until(EC.presence_of_all_elements_located((type, identifier)))
    
    def click(self, identifier="", type=By.XPATH, attempts=4):
        """Click an element, retrying before asking for a manual click.

        Pages that re-render (TCGplayer's orders table) make the element stale, and
        animating widgets (USPS date picker) cover it for a moment, so re-find it
        and retry; if something still covers it, fall back to a JavaScript click.
        """
        last_error = None
        for attempt in range(attempts):
            try:
                element = WebDriverWait(self, self.wait_time).until(EC.element_to_be_clickable((type, identifier)))
                self.execute_script("arguments[0].scrollIntoView({block: 'center'});", element)
                try:
                    element.click()
                except ElementClickInterceptedException:
                    if attempt < attempts - 1:
                        raise
                    self.execute_script("arguments[0].click();", element)
                self.sleep(1)
                return
            except (StaleElementReferenceException, ElementClickInterceptedException) as e:
                last_error = e
                time.sleep(1)
            except Exception as e:
                last_error = e
                break
        print(f"Couldn't click {identifier}: {type_name(last_error)}: {str(last_error).splitlines()[0] if str(last_error) else ''}")
        input('Click on the element then press Enter when ready')
    
    def go(self, url):
        self.get(url)

    def click_many(self, xpaths):
            for xpath in xpaths:
                self.click(xpath)
    
    def fill(self, identifier, input_string, type=By.XPATH, attempts=4):
        """Type into a field once it is visible and enabled, retrying before asking."""
        last_error = None
        for _ in range(attempts):
            try:
                element = WebDriverWait(self, self.wait_time).until(EC.element_to_be_clickable((type, identifier)))
                self.execute_script("arguments[0].scrollIntoView({block: 'center'});", element)
                element.send_keys(input_string)
                return
            except (StaleElementReferenceException, ElementNotInteractableException) as e:
                last_error = e
                time.sleep(1)
            except Exception as e:
                last_error = e
                break
        print(f"Couldn't fill {identifier}: {type_name(last_error)}: {str(last_error).splitlines()[0] if str(last_error) else ''}")
        input('Fill in that field yourself, then press Enter')

    def select(self, identifier, value, i_type=By.XPATH):
        dropdown_menu = self.find(identifier, type=i_type)
        select = Select(dropdown_menu)
        select.select_by_value(str(value))
    
    def new_tab(self):
        self.switch_to.new_window('tab')
    
    def clear(self, identifier, type=By.XPATH):
        self.find(identifier).clear()
    
    def wait(self):
        input('Press Enter')
    
    def sleep(self, t=2):
        time.sleep(t)

    def execute_commands(self, commands):
        for command in commands:
            action = command[0]
            args = command[1:] if len(command) > 1 else []

            if hasattr(self, action):
                execute = getattr(self, action)
                execute(*args)
            else:
                raise ValueError(f"Invalid action: {action}")