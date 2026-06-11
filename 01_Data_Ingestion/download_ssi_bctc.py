import os
import time
import glob
import shutil
import datetime
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.common.action_chains import ActionChains
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.chrome import ChromeDriverManager
import pandas as pd


# =============================================================================
# CONFIG
# =============================================================================
DOWNLOAD_ROOT   = "D:/project/chungkhoan_pds/1.Data Raw/"
USERNAME        = "253614"
PASSWORD        = "Vophuoc1@@"
TICKER          = "VNM"

# Tự động tính 3 mốc năm cách nhau 3 năm tính từ năm hiện tại
# VD: 2026 → [2026, 2023, 2020] | 2025 → [2025, 2022, 2019]
_BASE_YEAR  = datetime.datetime.now().year
TARGET_YEARS = [_BASE_YEAR, _BASE_YEAR - 3, _BASE_YEAR - 6]

# Các kỳ báo cáo cần tải (title trên dropdown SSI)
PERIODS = [
    {"title": "Năm",     "type": "YEAR",   "suffix": "_NAM",    "years": [_BASE_YEAR]},
    {"title": "Quý",     "type": "QUARTER","suffix": "_QUY",    "years": TARGET_YEARS},
    {"title": "6 Tháng", "type": "6MONTH", "suffix": "_6THANG", "years": TARGET_YEARS},
    {"title": "9 Tháng", "type": "9MONTH", "suffix": "_9THANG", "years": TARGET_YEARS},
]

# 3 tab báo cáo trên SSI
REPORT_TABS = [
    {"index": 1, "type": "CDKT", "folder": "candoiketoan"},
    {"index": 2, "type": "KQKD", "folder": "ketquakinhdoanh"},
    {"index": 3, "type": "LCTT", "folder": "luuchuyentiente"},
]

# Mapping (period_type, report_type) → tên folder Google Drive
FOLDER_MAP = {
    ("YEAR",    "CDKT"): "1. YEAR - BCDKT",
    ("YEAR",    "KQKD"): "2. YEAR - KQKD",
    ("YEAR",    "LCTT"): "3. YEAR - LCTT",
    ("QUARTER", "CDKT"): "4. QUARTER - BCDKT",
    ("QUARTER", "KQKD"): "5. QUARTER - KQKD",
    ("QUARTER", "LCTT"): "6. QUARTER - LCTT",
    ("6MONTH",  "CDKT"): "7. 6 MONTHS - BCDKT",
    ("6MONTH",  "KQKD"): "8. 6 MONTHS - KQKD",
    ("6MONTH",  "LCTT"): "9. 6 MONTHS - LCTT",
    ("9MONTH",  "CDKT"): "10. 9 MONTHS - BCDKT",
    ("9MONTH",  "KQKD"): "11. 9 MONTHS - KQKD",
    ("9MONTH",  "LCTT"): "12. 9 MONTHS - LCTT",
}

# CSS nút tải xuống (dùng chung cho cả 3 tab)
CSS_DOWNLOAD_BTN = (
    "#goldenLayout > div > div > div > div.lm_items > div:nth-child(1) > div > div > "
    "div:nth-child(1) > div > div > div.tab-content.flex-fill.h-auto.d-flex.flex-column > "
    "div.d-flex.flex-column.flex-fill > div.d-flex.justify-content-end.flex-shrink-0 > a"
)


# =============================================================================
# HELPER: CHROME SETUP
# =============================================================================
def create_driver(download_path: str) -> webdriver.Chrome:
    options = Options()
    options.add_experimental_option("prefs", {
        "download.default_directory":                               download_path,
        "download.prompt_for_download":                             False,
        "download.directory_upgrade":                               True,
        "safebrowsing.enabled":                                     True,
        "safebrowsing.disable_download_protection":                 True,
        "profile.default_content_settings.popups":                  0,
        "profile.default_content_setting_values.automatic_downloads": 1,
        "profile.default_content_setting_values.notifications":     2,  # block popup "Show notifications"
    })
    options.add_argument("--safebrowsing-disable-download-protection")
    options.add_argument("--disable-blink-features=AutomationControlled")
    options.add_argument("--start-maximized")
    options.add_argument("--ignore-certificate-errors")

    driver = webdriver.Chrome(
        service=Service(ChromeDriverManager().install()),
        options=options,
    )
    driver.execute_cdp_cmd("Page.setDownloadBehavior", {
        "behavior": "allow",
        "downloadPath": download_path,
    })
    return driver


# =============================================================================
# HELPER: FILE MANAGEMENT
# =============================================================================
def wait_and_move_file(download_dir: str, dest_path: str, timeout: int = 60):
    """Chờ file .xlsx tải xong rồi move vào dest_path."""
    start = time.time()

    while time.time() - start < timeout:
        # Còn file đang tải dở → chờ tiếp
        if glob.glob(os.path.join(download_dir, "*.crdownload")):
            time.sleep(1)
            continue

        xlsx_files = glob.glob(os.path.join(download_dir, "*.xlsx"))
        if xlsx_files:
            latest = max(xlsx_files, key=os.path.getctime)
            # Chỉ nhận file vừa tạo trong vòng 30s
            if time.time() - os.path.getctime(latest) < 30:
                time.sleep(1)  # nhả file lock
                if os.path.exists(dest_path):
                    os.remove(dest_path)
                shutil.move(latest, dest_path)
                print(f"      ✅ Saved: {os.path.basename(dest_path)}")
                return

        time.sleep(1)

    print(f"      ⚠️ Timeout: không tìm thấy file tải về cho {os.path.basename(dest_path)}")


def build_dest_path(root: str, period_type: str, report_type: str, ticker: str, filename: str) -> str:
    """
    Tạo đường dẫn đích theo format Google Drive.
    VD: root/1. YEAR - BCDKT/VNM/VNM_CDKT_NAM.xlsx
    """
    folder_name = FOLDER_MAP.get((period_type, report_type), f"{period_type}_{report_type}")
    target_dir = os.path.join(root, folder_name, ticker)
    os.makedirs(target_dir, exist_ok=True)
    return os.path.join(target_dir, filename)


# =============================================================================
# HELPER: SELENIUM ACTIONS
# =============================================================================
def click_element(driver: webdriver.Chrome, element):
    """Click an element via JS (tránh bị blocked bởi overlay)."""
    driver.execute_script("arguments[0].click();", element)


def select_period_type(driver: webdriver.Chrome, wait: WebDriverWait, period_title: str):
    """
    Chọn kỳ báo cáo từ dropdown 'Xem theo': Năm / Quý / 6 Tháng / 9 Tháng
    Button index [0] trong DOM = button Xem theo (title thay đổi theo kỳ đang chọn)
    """
    print(f"  🔄 Chuyển sang kỳ: {period_title}")

    # Button Xem theo luôn là button đầu tiên có text hiển thị
    # (DOM có 2 bộ duplicate, lấy cái đầu tiên có text)
    btn = wait.until(EC.element_to_be_clickable(
        (By.XPATH, '(//button[contains(@class,"dropdown-toggle") and string-length(normalize-space()) > 0])[1]')
    ))
    click_element(driver, btn)
    time.sleep(0.8)

    # Scope vào dropdown đang show để tránh nhầm
    # Dùng ActionChains thay vì JS click vì SSI dùng React
    option = wait.until(EC.element_to_be_clickable(
        (By.XPATH, f'//div[contains(@class,"dropdown-menu") and contains(@class,"show")]//a[@title="{period_title}"]')
    ))
    ActionChains(driver).move_to_element(option).click().perform()
    print(f"    ✅ Đã chọn: {period_title}")
    time.sleep(3)  # chờ data reload


def select_year(driver: webdriver.Chrome, wait: WebDriverWait, year: int):
    """
    Chọn năm từ dropdown 'Năm gần nhất'.
    Button index [2] trong DOM = button Năm gần nhất (title = năm đang chọn, VD: 2026)
    """
    print(f"    📅 Chọn năm: {year}")

    # Button Năm gần nhất luôn là button thứ 2 có text hiển thị
    btn = wait.until(EC.element_to_be_clickable(
        (By.XPATH, '(//button[contains(@class,"dropdown-toggle") and string-length(normalize-space()) > 0])[2]')
    ))
    click_element(driver, btn)
    time.sleep(0.8)

    # Scope vào dropdown đang show để tránh nhầm
    # Dùng ActionChains thay vì JS click vì SSI dùng React
    option = wait.until(EC.element_to_be_clickable(
        (By.XPATH, f'//div[contains(@class,"dropdown-menu") and contains(@class,"show")]//a[@title="{year}"]')
    ))
    ActionChains(driver).move_to_element(option).click().perform()
    time.sleep(3)  # chờ data reload


def download_report_tab(driver: webdriver.Chrome, wait: WebDriverWait,
                        tab_index: int, report_type: str, report_folder: str,
                        period_type: str, ticker: str, year: int,
                        period_suffix: str, download_dir: str, root_dir: str):
    """Click vào 1 tab báo cáo, bấm tải, move file về đúng chỗ."""
    try:
        # Click tab (CDKT / KQKD / LCTT)
        tab = driver.find_element(By.CSS_SELECTOR, f"ul > li:nth-child({tab_index}) > a")
        click_element(driver, tab)
        time.sleep(1.5)

        # Click nút tải xuống
        btn_download = wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, CSS_DOWNLOAD_BTN)))
        click_element(driver, btn_download)

        # Đặt tên file và move về đúng folder
        # VD: VNM_CDKT_QUY_2026.xlsx | VNM_CDKT_NAM.xlsx
        if period_type == "YEAR":
            filename = f"{ticker}_{report_type}{period_suffix}.xlsx"
        else:
            filename = f"{ticker}_{report_type}{period_suffix}_{year}.xlsx"

        dest = build_dest_path(root_dir, period_type, report_type, ticker, filename)
        wait_and_move_file(download_dir, dest)

    except Exception as e:
        print(f"      ❌ Lỗi tải {report_type} ({period_type} {year}): {e}")


# =============================================================================
# MAIN
# =============================================================================
def run(ticker: str = TICKER):
    abs_root = os.path.abspath(DOWNLOAD_ROOT)
    os.makedirs(abs_root, exist_ok=True)

    driver = create_driver(abs_root)
    wait   = WebDriverWait(driver, 20)

    try:
        # --- ĐĂNG NHẬP ---
        print("🔑 Đăng nhập SSI iBoard...")
        driver.get("https://iboard.ssi.com.vn/auth/login")

        try:
            wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, "#btnToLoginSSO"))).click()
        except Exception:
            pass  # Nút này không phải lúc nào cũng xuất hiện

        wait.until(EC.visibility_of_element_located((By.CSS_SELECTOR, "#txt-username"))).send_keys(USERNAME)
        driver.find_element(By.CSS_SELECTOR, "#txt-password").send_keys(PASSWORD)
        driver.find_element(By.CSS_SELECTOR, "#loginForm > div:nth-child(3) > button").click()
        time.sleep(20)

        # Xử lý popup "Đăng ký thiết bị tin cậy" (chỉ xuất hiện lần đầu hoặc thiết bị lạ)
        try:
            btn_xacnhan = WebDriverWait(driver, 15).until(EC.element_to_be_clickable(
                (By.XPATH, '//button[normalize-space(text())="Xác nhận"]')
            ))
            btn_xacnhan.click()
            print("✅ Đã xác nhận thiết bị tin cậy")
            time.sleep(2)
        except Exception:
            pass  # Không có popup thì bỏ qua

        # --- VÀO TRANG PHÂN TÍCH CƠ BẢN ---
        print(f"📊 Vào trang phân tích, nhập mã {ticker}...")
        driver.get("https://iboard.ssi.com.vn/analysis/fundamental-analysis")

        wait.until(EC.presence_of_element_located((By.TAG_NAME, "iframe")))
        driver.switch_to.frame(driver.find_elements(By.TAG_NAME, "iframe")[0])

        # Nhập mã chứng khoán
        xpath_search = (
            '//*[@id="goldenLayout"]/div/div/div/div[2]/div[1]/div/div/div[1]'
            '/div/div/div[1]/div[1]/div[1]/div/div[1]/div'
        )
        for attempt in range(3):
            try:
                search_box = wait.until(EC.element_to_be_clickable((By.XPATH, xpath_search)))
                click_element(driver, search_box)
                time.sleep(1.5)
                ActionChains(driver).send_keys(ticker).pause(0.5).send_keys(Keys.ENTER).perform()
                print(f"✅ Đã nhập mã {ticker}")
                time.sleep(5)
                break
            except Exception as e:
                print(f"  ⚠️ Retry nhập mã ({attempt + 1}/3): {e}")
                time.sleep(2)

        # --- TẢI BÁO CÁO THEO TỪNG KỲ ---
        for period in PERIODS:
            select_period_type(driver, wait, period["title"])

            for year in period["years"]:
                # Kỳ NĂM không cần chọn năm (SSI tự hiển thị nhiều năm liền)
                if period["type"] != "YEAR":
                    select_year(driver, wait, year)

                print(f"  ⬇️ Tải {period['title']} - {year}...")
                for tab in REPORT_TABS:
                    download_report_tab(
                        driver, wait,
                        tab_index     = tab["index"],
                        report_type   = tab["type"],
                        report_folder = tab["folder"],
                        period_type   = period["type"],
                        ticker        = ticker,
                        year          = year,
                        period_suffix = period["suffix"],
                        download_dir  = abs_root,
                        root_dir      = abs_root,
                    )

        print("\n🎉 DONE! Tất cả báo cáo đã tải xong.")

    except Exception as e:
        print(f"❌ Lỗi chương trình: {e}")

    finally:
        driver.quit()


if __name__ == "__main__":
    # Đọc danh sách ticker từ file Excel
    df = pd.read_excel("D:/project/chungkhoan_pds/2.Dimention/Dim_Company.xlsx")
    ticker_list = df["Ticker"].dropna().unique().tolist()
    
    print(f"📋 Tổng số mã: {len(ticker_list)}")
    print(f"📋 Danh sách: {ticker_list}")
    
    for ticker in ticker_list:
        print(f"\n{'='*50}")
        print(f"🚀 Bắt đầu tải: {ticker}")
        print(f"{'='*50}")
        run(ticker)
