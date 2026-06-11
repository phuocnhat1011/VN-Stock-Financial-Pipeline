import os
import logging
import time
import pandas as pd

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s [%(levelname)s] %(message)s',
    datefmt='%Y-%m-%d %H:%M:%S',
    handlers=[
        logging.StreamHandler(),
        logging.FileHandler('BCDKT_combine.log', encoding='utf-8'),
    ]
)
logger = logging.getLogger(__name__)
# =============================================================================
# Config 
# =============================================================================
DIM_FOLDER    = 'D:/project/chungkhoan_pds/2.Dimention/'
RAW_FOLDER    = 'D:/project/chungkhoan_pds/1.Data Raw/'
OUTPUT_FOLDER = 'D:/project/chungkhoan_pds/4.Output/'

SUBFOLDERS = {
    'year':    '1. YEAR - BCDKT/',
    'quarter': '4. QUARTER - BCDKT/',
    'month6':  '7. 6 MONTHS - BCDKT/',
    'month9':  '10. 9 MONTHS - BCDKT',
}

OUTPUT_FILES = {
    'year':    'BCDKT_Year_combined_fact_table.csv',
    'quarter': 'BCDKT_Quarter_combined_fact_table.csv',
    'month6':  'BCDKT_6Months_combined_fact_table.csv',
    'month9':  'BCDKT_9Months_combined_fact_table.csv',
    'final':   'BCDKT_Final_combined_fact_table.csv',
}

FACT_COLUMNS = [
    'BalanceSheetID', 'CompanyID', 'DateKey',
    'IndicatorID', 'PeriodTypeID', 'ConsolidationStatusID',
    'AuditStatusID', 'Value_VND',
]

PIVOT_COLUMNS_LIST = [
    'tổng cộng tài sản',
    'tài sản ngắn hạn',
    'tài sản tài chính ngắn hạn',
    'tiền và tương đương tiền',
    'tiền',
    'các khoản tương đương tiền',
    'giá trị thuần đầu tư tài sản tài chính ngắn hạn',
    'các tài sản tài chính ghi nhận thông qua lãi/lỗ (fvtpl)',
    'các khoản đầu tư nắm giữ đến ngày đáo hạn (htm)',
    'các khoản cho vay',
    'các khoản tài chính sẵn sàng để bán (afs)',
    'dự phòng giảm giá chứng khoán kinh doanh',
    'tổng các khoản phải thu',
    'các khoản phải thu (từ 2016)',
    'phải thu khách hàng',
    'thuế giá trị gia tăng được khấu trừ',
    'phải thu các dịch vụ ctck cung cấp',
    'trả trước người bán',
    'phải thu nội bộ',
    'phải thu về lỗi giao dịch ck',
    'phải thu về hoạt động giao dịch chứng khoán',
    'phải thu về xdcb',
    'phải thu về cho vay ngắn hạn',
    'phải thu khác',
    'dự phòng suy giảm giá trị các khoản phải thu',
    'dự phòng nợ khó đòi',
    'tài sản thiếu chờ xử lý',
    'hàng tồn kho (ròng)',
    'hàng tồn kho',
    'dự phòng giảm giá htk',
    'tài sản lưu động khác lớn',
    'tạm ứng',
    'vật tư văn phòng, công cụ, dụng cụ',
    'chi phí trả trước ngắn hạn',
    'cầm cố, thế chấp, ký quỹ và ký cược ngắn hạn',
    'thuế vat được khấu trừ',
    'phải thu thuế khác',
    'giao dịch mua bán lại trái phiếu chính phủ',
    'tài sản lưu động khác',
    'dự phòng suy giảm giá trị tsnh khác',
    'tài sản dài hạn',
    'tài sản tài chính dài hạn',
    'phải thu dài hạn',
    'phải thu khách hàng dài hạn',
    'trả trước người bán dài hạn',
    'vốn kinh doanh ở các đơn vị trực thuộc',
    'phải thu nội bộ dài hạn',
    'phải thu về cho vay dài hạn',
    'phải thu dài hạn khác',
    'dự phòng phải thu dài hạn',
    'đầu tư dài hạn',
    'đầu tư vào các công ty con',
    'đầu tư vào công ty liên kết',
    'đầu tư chứng khoán dài hạn',
    'đầu tư dài hạn khác',
    'dự phòng giảm giá tài sản tài chính dài hạn',
    'tài sản cố định',
    'gtcl tscđ hữu hình',
    'nguyên giá tscđ hữu hình',
    'khấu hao lũy kế tscđ hữu hình',
    'đánh giá tscđhh theo giá trị hợp lý',
    'gtcl tài sản thuê tài chính',
    'nguyên giá tài sản thuê tài chính',
    'khấu hao lũy kế tài sản thuê tài chính',
    'đánh giá tscđttc theo giá trị hợp lý',
    'gtcl tài sản cố định vô hình',
    'nguyên giá tscđ vô hình',
    'khấu hao lũy kế tscđ vô hình',
    'đánh giá tscđvh theo giá trị hợp lý',
    'xây dựng cơ bản dở dang (trước 2015)',
    'giá trị ròng bất động sản đầu tư',
    'nguyên giá bất động sản đầu tư',
    'khấu hao lũy kế bất động sản đầu tư',
    'đánh giá bđsđt theo giá trị hợp lý',
    'tài sản dở dang dài hạn',
    'chi phí sản xuất, kinh doanh dở dang dài hạn',
    'xây dựng cơ bản dở dang',
    'tài sản dài hạn khác',
    'cầm cố, thế chấp, ký quỹ và ký cược dài hạn',
    'trả trước dài hạn',
    'thuế thu nhập hoãn lại phải thu',
    'thiết bị, vật tư, phụ tùng thay thế dài hạn',
    'tiền chi nộp quỹ hỗ trợ thanh toán',
    'các tài sản dài hạn khác',
    'lợi thế thương mại',
    'dự phòng suy giảm giá trị tài sản dài hạn',
    'nợ phải trả',
    'nợ ngắn hạn',
    'vay và nợ thuê tài chính ngắn hạn',
    'vay nợ ngắn hạn',
    'nợ thuê tài chính ngắn hạn',
    'vay tài sản tài chính ngắn hạn',
    'trái phiếu chuyển đổi ngắn hạn',
    'trái phiếu phát hành ngắn hạn',
    'vay quỹ hỗ trợ thanh toán',
    'phải trả hoạt động giao dịch chứng khoán',
    'phải trả về lỗi giao dịch các tài sản tài chính',
    'phải trả người bán ngắn hạn',
    'người mua trả tiền trước ngắn hạn',
    'các khoản phải trả về thuế',
    'phải trả người lao động',
    'các khoản trích nộp phúc lợi nhân viên',
    'chi phí phải trả',
    'phải trả nội bộ',
    'doanh thu chưa thực hiện ngắn hạn',
    'nhận ký quỹ, ký cược ngắn hạn',
    'phải trả về xây dựng cơ bản',
    'phải trả cổ tức, gốc và lãi trái phiếu',
    'phải trả tổ chức phát hành chứng khoán',
    'phải trả khác',
    'dự phòng các khoản phải trả ngắn hạn',
    'quỹ khen thưởng phúc lợi',
    'quỹ bình ổn giá',
    'giao dịch mua bán lại trái phiếu chính phủ (nợ nh)',
    'nợ dài hạn',
    'vay và nợ thuê tài sàn tài chính dài hạn',
    'vay dài hạn',
    'nợ thuê tài chính dài hạn',
    'vay tài sản tài chính dài hạn',
    'trái phiếu chuyển đổi dài hạn',
    'trái phiếu phát hành dài hạn',
    'phải trả nhà cung cấp dài hạn',
    'người mua trả tiền trước dài hạn',
    'chi phí phải trả dài hạn',
    'phải trả nội bộ dài hạn',
    'phải trả nội bộ về vốn kinh doanh',
    'doanh thu chưa thực hiện',
    'nhận ký quỹ, ký cược dài hạn',
    'phải trả dài hạn khác',
    'cổ phiếu ưu đãi',
    'dự phòng trợ cấp thôi việc',
    'dự phòng các khoản công nợ dài hạn',
    'quỹ bảo vệ nhà đầu tư',
    'thuế thu nhập hoãn lại phải trả',
    'quỹ phát triển khoa học công nghệ',
    'vốn chủ sở hữu',
    'vốn và các quỹ',
    'vốn đầu tư của chủ sở hữu',
    'vốn góp',
    'thặng dư vốn cổ phần',
    'quyền chọn chuyển đổi trái phiếu',
    'vốn khác',
    'cổ phiếu quỹ',
    'chêch lệch đánh giá lại tài sản',
    'chêch lệch tỷ giá',
    'quỹ dự trữ điều lệ',
    'quỹ đầu tư và phát triển',
    'quỹ dự phòng tài chính',
    'quỹ khác',
    'lợi nhuận chưa phân phối',
    'lợi nhuận đã thực hiện',
    'lợi nhuận chưa thực hiện',
    'lợi ích cổ đông thiểu số',
    'vốn ngân sách nhà nước và quỹ khác',
    'quỹ khen thưởng , phúc lợi (trước 2010)',
    'vốn ngân sách nhà nước',
    'nguồn kinh phí đã hình thành tscđ',
    'lợi ích của cổ đông thiểu số (trước 2015)',
    'tổng cộng nguồn vốn',
    'lợi nhuận đã phân phối cho nhà đầu tư',
    'lợi nhuận đã phân phối cho nhà đầu trong năm',
    'các khoản phải thu khách hàng',
    'phải thu các dịch vụ ctck',
    'tổng tài sản dở dang dài hạn',
    'tổng lợi ích cổ đông thiểu số',
    'tổng quỹ khen thưởng phúc lợi',
]

# =============================================================================
# Functions
# =============================================================================
def load_dimensions(dim_folder):
    logger.info("Loading dimension tables...")
    try:
        dim_company = pd.read_excel(
            os.path.join(dim_folder, 'Dim_Company.xlsx'))
        dim_consolidation = pd.read_excel(
            os.path.join(dim_folder, 'Dim_ConsolidationStatus.xlsx'))
        dim_indicator = pd.read_excel(
            os.path.join(dim_folder, 'Dim_Indicator.xlsx'))
        dim_indicator = dim_indicator.loc[dim_indicator['ReportType'] == 'CĐKT']
        dim_period = pd.read_excel(
            os.path.join(dim_folder, 'Dim_PeriodType.xlsx'))
        dim_audit = pd.read_excel(
            os.path.join(dim_folder, 'Dim_AuditStatus.xlsx'))
        logger.info(f"  Dim_Company    : {len(dim_company)} rows")
        logger.info(f"  Dim_Indicator  : {len(dim_indicator)} rows (filtered CĐKT)")
        logger.info("Dimension tables loaded successfully.")
        return dim_company, dim_indicator, dim_consolidation, dim_period, dim_audit
    except FileNotFoundError as e:
        logger.error(f"Dimension file not found: {e}")
        raise

def read_and_merge_excel_files(folder_path, ticker):
    excel_files = [f for f in os.listdir(folder_path) if f.endswith('.xlsx')]
    if not excel_files:
        logger.warning(f"  [{ticker}] Không tìm thấy file .xlsx nào, bỏ qua.")
        return None

    dfs = []
    for file in excel_files:
        file_path = os.path.join(folder_path, file)
        df = pd.read_excel(file_path, skiprows=6, header=1, skipfooter=2, engine='openpyxl')
        dfs.append(df)
    logger.info(f"  [{ticker}] Đọc {len(dfs)} file(s).")

    key_column = 'CHỈ TIÊU'
    result_df = dfs[0]
    for df in dfs[1:]:
        result_df = pd.merge(result_df, df, on=key_column, how='outer', suffixes=('', '_new'))

    dup_cols = [c for c in result_df.columns if c.endswith('_new')]
    result_df = result_df.drop(columns=dup_cols)

    result_df[key_column] = result_df[key_column].str.strip().str.lower()
    return result_df


def build_pivot_table(result_df):
    unpivot_table = pd.melt(result_df, id_vars={'CHỈ TIÊU'}, var_name='Year', value_name='Value')
    pivot_table = pd.pivot_table(
        unpivot_table, values='Value', index='Year', columns='CHỈ TIÊU', aggfunc='sum'
    )
    pivot_table = pivot_table.reset_index()

    pivot_table['các khoản phải thu khách hàng'] = (
        pivot_table['các khoản phải thu (từ 2016)'] + pivot_table['phải thu khách hàng']
    )
    pivot_table['phải thu các dịch vụ ctck'] = (
        pivot_table['phải thu các dịch vụ ctck cung cấp']
        + pivot_table['phải thu về hoạt động giao dịch chứng khoán']
    )
    pivot_table['tổng tài sản dở dang dài hạn'] = (
        pivot_table['tài sản dở dang dài hạn']
        + pivot_table['xây dựng cơ bản dở dang (trước 2015)']
        + pivot_table['xây dựng cơ bản dở dang']
    )
    pivot_table['tổng lợi ích cổ đông thiểu số'] = pivot_table['lợi ích cổ đông thiểu số']
    pivot_table['tổng quỹ khen thưởng phúc lợi'] = (
        pivot_table['quỹ khen thưởng phúc lợi'] + pivot_table['vốn ngân sách nhà nước và quỹ khác']
    )
    return pivot_table


def add_datekey_year(df):
    """Tính DateKey và PeriodTypeID cho kỳ năm."""
    df['DateKey']      = (df['Year'].astype(str) + '1231').astype(int)
    df['PeriodTypeID'] = 5
    return df

def add_datekey_quarter(df):
    """Tính DateKey và PeriodTypeID cho kỳ quý."""
    df[['Quarter_Part', 'Year_Part']] = df['Year'].str.split(' ', expand=True)
    map_date_suffix = {'Q1': '0331', 'Q2': '0630', 'Q3': '0930', 'Q4': '1231'}
    map_period      = {'Q1': 1,      'Q2': 2,      'Q3': 3,      'Q4': 4}
    df['DateKey']      = (df['Year_Part'] + df['Quarter_Part'].map(map_date_suffix)).fillna(0).astype(int)
    df['PeriodTypeID'] = df['Quarter_Part'].map(map_period)
    df = df.drop(columns=['Quarter_Part', 'Year_Part'])
    return df

def add_datekey_6month(df):
    """Tính DateKey và PeriodTypeID cho kỳ 6 tháng."""
    df['Year']         = df['Year'].str.replace('6M ', '', regex=False)
    df['DateKey']      = (df['Year'] + '0630').astype(int)
    df['PeriodTypeID'] = 6
    return df
  
def add_datekey_9month(df):
    """Tính DateKey và PeriodTypeID cho kỳ 9 tháng."""
    df['Year']         = df['Year'].str.replace('9M ', '', regex=False) 
    df['DateKey']      = (df['Year'] + '0930').astype(int) 
    df['PeriodTypeID'] = 7 
    return df


def build_fact_table(pivot_table, dim_indicator, dim_company, ticker, date_fn):
    match = dim_company.loc[dim_company['Ticker'] == ticker]
    if match.empty:
        # Tùy bạn đang dùng print hay logger thì để lại cho đúng
        print(f"[WARNING]   Ticker '{ticker}' không tìm thấy trong Dim_Company, bỏ qua.")
        return None
    company_id = match['CompanyID'].values[0]

    # ==========================================
    # ĐOẠN MỚI THÊM: Lọc ra các cột hợp lệ
    # ==========================================
    valid_cols = [col for col in PIVOT_COLUMNS_LIST if col in pivot_table.columns]

    # ==========================================
    # ĐOẠN SỬA: Đưa valid_cols vào value_vars
    # ==========================================
    fact_temp = pd.melt(
        pivot_table,
        id_vars='Year',
        value_vars=valid_cols,  # <--- Đổi PIVOT_COLUMNS_LIST thành valid_cols ở đây
        var_name='CHỈ TIÊU',
        value_name='Value',
    )
    
    fact_temp = fact_temp.rename(columns={'Value': 'Value_VND', 'CHỈ TIÊU': 'IndicatorName'})
    dim_ind   = dim_indicator.copy()
    dim_ind['IndicatorName'] = dim_ind['IndicatorName'].str.lower().str.strip()
    fact_temp['IndicatorName'] = fact_temp['IndicatorName'].str.lower()
    fact_temp = pd.merge(fact_temp, dim_ind, on='IndicatorName', how='left')

    fact_temp = fact_temp[['Year', 'IndicatorID', 'Value_VND']].copy()
    fact_temp = date_fn(fact_temp)
    fact_temp['ConsolidationStatusID'] = 1
    fact_temp['AuditStatusID']         = 1
    fact_temp['CompanyID']             = company_id
    
    # ID cho BCDKT
    fact_temp['BalanceSheetID']        = fact_temp.index + 1
    return fact_temp[FACT_COLUMNS].copy()


def process_period(main_folder, dim_company, dim_indicator, date_fn, period_label):
    logger.info(f"{'='*55}")
    logger.info(f"Bắt đầu xử lý kỳ: {period_label.upper()}")
    logger.info(f"Folder: {main_folder}")
    logger.info(f"{'='*55}")

    if not os.path.exists(main_folder):
        logger.error(f"Folder không tồn tại: {main_folder}")
        return None

    t_start   = time.time()
    all_facts = []
    tickers   = [d for d in os.listdir(main_folder) if os.path.isdir(os.path.join(main_folder, d))]
    logger.info(f"Tìm thấy {len(tickers)} công ty.")

    for ticker in tickers:
        folder_path = os.path.join(main_folder, ticker)
        try:
            result_df = read_and_merge_excel_files(folder_path, ticker)
            if result_df is None:
                continue

            pivot_table = build_pivot_table(result_df)
            fact_df     = build_fact_table(pivot_table, dim_indicator, dim_company, ticker, date_fn)
            if fact_df is None:
                continue

            all_facts.append(fact_df)
            logger.info(f"  [{ticker}] OK — {len(fact_df):,} rows")

        except Exception as e:
            logger.error(f"  [{ticker}] LỖI: {e}")

    if not all_facts:
        logger.warning(f"Không có dữ liệu nào cho kỳ {period_label}.")
        return None

    combined = pd.concat(all_facts, ignore_index=True)
    combined['BalanceSheetID'] = combined.index + 1

    elapsed = time.time() - t_start
    logger.info(f"Hoàn thành {period_label.upper()}: {len(combined):,} rows tổng | {elapsed:.1f}s")
    return combined
# ==================================================================================================
# Main
# ==================================================================================================
def main():
    total_start = time.time()
    os.makedirs(OUTPUT_FOLDER, exist_ok=True)

    dim_company, dim_indicator, _, _, _ = load_dimensions(DIM_FOLDER)

    result_year = process_period(
        main_folder   = os.path.join(RAW_FOLDER, SUBFOLDERS['year']),
        dim_company   = dim_company,
        dim_indicator = dim_indicator,
        date_fn       = add_datekey_year,
        period_label  = 'year',
    )

    result_quarter = process_period(
        main_folder   = os.path.join(RAW_FOLDER, SUBFOLDERS['quarter']),
        dim_company   = dim_company,
        dim_indicator = dim_indicator,
        date_fn       = add_datekey_quarter,
        period_label  = 'quarter',
    )

    result_month6 = process_period(
        main_folder   = os.path.join(RAW_FOLDER, SUBFOLDERS['month6']),
        dim_company   = dim_company,
        dim_indicator = dim_indicator,
        date_fn       = add_datekey_6month,
        period_label  = '6month',
    )

    result_month9 = process_period(
        main_folder   = os.path.join(RAW_FOLDER, SUBFOLDERS['month9']),
        dim_company   = dim_company,
        dim_indicator = dim_indicator,
        date_fn       = add_datekey_9month,
        period_label  = '9month',
    )
    logger.info("Xuất file CSV từng kỳ...")
    for df, key in [(result_year, 'year'), (result_quarter, 'quarter'), (result_month6, 'month6'), (result_month9, 'month9')]:
        if df is not None:
            out_path = os.path.join(OUTPUT_FOLDER, OUTPUT_FILES[key])
            df.to_csv(out_path, index=False)
            logger.info(f"  Saved: {out_path} ({len(df):,} rows)")

    all_periods = [df for df in [result_year, result_quarter, result_month6,result_month9] if df is not None]
    if all_periods:
        df_final = pd.concat(all_periods, ignore_index=True)
        df_final['BalanceSheetID'] = df_final.index + 1
        out_path = os.path.join(OUTPUT_FOLDER, OUTPUT_FILES['final'])
        df_final.to_csv(out_path, index=False)
        logger.info(f"  Saved FINAL: {out_path} ({len(df_final):,} rows)")

    total_elapsed = time.time() - total_start

if __name__ == '__main__':
    main()
