from selenium.webdriver.chrome.options import Options

"""********************************************************************************************************************************************************
 * FILE          :  conftest.py
 * VERSION       :  2024 Refactor from Victor Matalonga (Original: June 2022 from Imen L’Hocine Mecerrem)
 ********************************************************************************************************************************************************"""

def pytest_setup_options():
    options = Options()
    options.add_argument('--disable-gpu')
    return options
