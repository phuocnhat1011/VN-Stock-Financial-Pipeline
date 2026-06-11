import os
import time
import pandas as pd

# =============================================================================
# Config 
# =============================================================================
DIM_FOLDER    = 'D:/project/chungkhoan_pds/2.Dimention/'
RAW_FOLDER    = 'D:/project/chungkhoan_pds/1.Data Raw/'
OUTPUT_FOLDER = 'D:/project/chungkhoan_pds/4.Output/'

SUBFOLDERS = {
    'year':    '2. YEAR - KQKD/',
    'quarter': '5. QUARTER - KQKD/',
    'month6':  '8. 6 MONTHS - KQKD/',
    'month9':  '11. 9 MONTHS - KQKD/',
}

OUTPUT_FILES = {
    'year':    'KQKD_Year_combined_fact_table.csv',
    'quarter': 'KQKD_Quarter_combined_fact_table.csv',
    'month6':  'KQKD_6Months_combined_fact_table.csv',
    'month9':  'KQKD_9Months_combined_fact_table.csv',
    'final':   'KQKD_Final_combined_fact_table.csv',
}

FACT_COLUMNS = [
    'IncomeStatementID', 'CompanyID', 'DateKey',
    'IndicatorID', 'PeriodTypeID', 'ConsolidationStatusID',
    'AuditStatusID', 'Value_VND',
]

PIVOT_COLUMNS_LIST = [
    'doanh thu hoạt động',
    'lãi từ các tài sản tài chính ghi nhận thông qua lãi/lỗ ( fvtpl)',
    'lãi bán các tài sản tài chính',
    'chêch lệch tăng đánh giá lại các tài sản tài chính thông qua lãi/lỗ',
    'cổ tức, tiền lãi phát sinh từ tài sản tài chính fvtpl',
    'lãi từ các khoản đầu tư nắm giữ đến ngày đáo hạn (htm)',
    'lãi từ các khoản cho vay và phải thu',
    'lãi từ các tài sản tài chính sẵn sàng để bán (afs)',
    'lãi từ các công cụ phát sinh phòng ngừa rủi ro',
    'doanh thu hoạt động môi giới chứng khoán',
    'doanh thu bảo lãnh phát hành chứng khoán',
    'doanh thu đại lý phát hành chứng khoán',
    'doanh thu hoạt động tư vấn đầu tư chứng khoán',
    'doanh thu hoạt động ủy thác, đấu giá',
    'doanh thu lưu ký chứng khoán',
    'doanh thu hoạt động đầu tư chứng khoán, góp vốn',
    'thu cho thuê sử dụng tài sản',
    'doanh thu hoạt động tư vấn tài chính',
    'doanh thu khác',
    'các khoản giảm trừ doanh thu',
    'doanh thu thuần về hoạt động kinh doanh',
    'chi phí hoạt động kinh doanh',
    'lỗ các tài sản tài chính ghi nhận thông qua lãi lỗ (fvtpl)',
    'lỗ bán các tài sản tài chính',
    'chêch lệch giảm đánh giá lại các tài sản tài chính fvtpl',
    'chi phí giao dịch mua các tài sản tài chính fvtpl',
    'lỗ các khoản đầu tư nắm giữ đến ngày đáo hạn (htm)',
    'chi phí lãi vay, lỗ từ các khoản cho vay và phải thu',
    'lỗ và ghi nhận chêch lệch đánh giá theo giá trị hợp lý tài sản tài chính sẵn sàng để bán (afs)',
    'cp dự phòng tstc, xử lý tổn thất các khoản phải thu khó đòi và lỗ suy giảm tstc và cp đi vay',
    'lỗ từ các tài sản tài chính phái sinh phòng ngừa rủi ro',
    'chi phí hoạt động tự doanh',
    'chi phí môi giới chứng khoán',
    'chi phí hoạt động bảo lãnh, đại lý phát hành chứng khoán',
    'chi phí tư vấn đầu tư chứng khoán',
    'chi phí hoạt động đấu giá, ủy thác',
    'chi phí lưu ký chứng khoán',
    'chi phí hoạt đông tư vấn tài chính',
    'chi phí các dịch vụ khác',
    'lợi nhuận gộp',
    'doanh thu hoạt động tài chính',
    'chêch lệch lãi tỷ giá hối đoái đã và chưa thực hiện',
    'doanh thu, dự thu cổ tức, lãi tiền gửi không cố định phát sinh trong kỳ',
    'lãi bán, thanh lý các khoản đầu tư vào công ty con, liên kết, liên doanh',
    'doanh thu khác về đầu tư',
    'chi phí tài chính',
    'chêch lệch lỗ tỷ giá hối đoái đã và chưa thực hiện',
    'chi phí lãi vay',
    'lỗ bán, thanh lý các khoản đầu tư vào công ty con, liên kết, liên doanh',
    'chi phí dự phòng suy giảm giá trị các khoản đầu tư tài chính dài hạn',
    'chi phí tài chính khác',
    'lãi/lỗ từ công ty liên doanh, liên kết',
    'chi phí bán hàng',
    'chi phí quản lý công ty chứng khoán',
    'kết quả hoạt động',
    'thu nhập khác ròng',
    'thu nhập khác',
    'chi phí khác',
    'lãi/lỗ từ công ty liên doanh (trước 2015)',
    'tổng lợi nhuận kế toán trước thuế',
    'lợi nhuận đã thực hiện',
    'lợi nhuận chưa thực hiện',
    'chi phí thuế thu nhập doanh nghiệp',
    'chi phí thuế thu nhập hiện hành',
    'chi phí thuế thu nhập hoãn lại',
    'lợi nhuận kế toán sau thuế',
    'lợi nhuận sau thuế phân bổ cho chủ sở hữu',
    'lnst trích các quỹ dự trữ điều lệ, quỹ dự phòng tài chính và rr nghề nghiệp theo quy định điều lệ công ty',
    'lợi ích cổ đông thiểu số',
    'thu nhập (lỗ) toàn diện khác sau thuế tndn',
    'lãi/lỗ từ đánh giá lại các khoản đầu tư giữ đến ngày đáo hạn',
    'lãi/lỗ từ đánh giá lại các tài sản tài chính sẵn sàng để bán',
    'lãi/lỗ toàn diện khác được chia từ hoạt động đầu tư vào công ty con, đầu tư liên kết, liên doanh',
    'lãi/lỗ từ đánh giá lại các công cụ tài chính phái sinh',
    'lãi/lỗ chêch lệch tỷ giá của hoạt động tại nước ngoài',
    'lãi/lỗ từ các khoản đầu tư vào công ty con, công ty liên kết, liên doanh chưa chia',
    'lãi/lỗ đánh giá công cụ phái sinh',
    'lãi/lỗ đánh giá lại tài sản cố định theo mô hình giá trị hợp lý',
    'thu nhập toàn diện phân bổ cho chủ sở hữu',
    'thu nhập toàn diện phân bổ cho cổ đông không kiểm soát',
    'thu nhập thuần trên cổ phiếu phổ thông',
    'lãi cơ bản trên cổ phiếu',
    'thu nhập pha loãng trên cổ phiếu',
    'ebit',
    'ebitda'
]

# =============================================================================
# Functions
# =============================================================================
def load_dimensions(dim_folder):
    print("[INFO] Loading dimension tables...")
    try:
        dim_company = pd.read_excel(
            os.path.join(dim_folder, 'Dim_Company.xlsx'), sheet_name='Trang tính1')
        dim_consolidation = pd.read_excel(
            os.path.join(dim_folder, 'Dim_ConsolidationStatus.xlsx'), sheet_name='Trang tính1')
        dim_indicator = pd.read_excel(
            os.path.join(dim_folder, 'Dim_Indicator.xlsx'), sheet_name='Trang tính1')
        
        # Filter for Income Statement (KQKD)
        dim_indicator = dim_indicator.loc[dim_indicator['ReportType'] == 'KQKD']
        
        dim_period = pd.read_excel(
            os.path.join(dim_folder, 'Dim_PeriodType.xlsx'), sheet_name='Trang tính1')
        dim_audit = pd.read_excel(
            os.path.join(dim_folder, 'Dim_AuditStatus.xlsx'), sheet_name='Trang tính1')
        
        print(f"[INFO]   Dim_Company    : {len(dim_company)} rows")
        print(f"[INFO]   Dim_Indicator  : {len(dim_indicator)} rows (filtered KQKD)")
        print("[INFO] Dimension tables loaded successfully.")
        return dim_company, dim_indicator, dim_consolidation, dim_period, dim_audit
    except FileNotFoundError as e:
        print(f"[ERROR] Dimension file not found: {e}")
        raise

def read_and_merge_excel_files(folder_path, ticker):
    excel_files = [f for f in os.listdir(folder_path) if f.endswith('.xlsx')]
    if not excel_files:
        print(f"[WARNING]   [{ticker}] Không tìm thấy file .xlsx nào, bỏ qua.")
        return None

    dfs = []
    for file in excel_files:
        file_path = os.path.join(folder_path, file)
        df = pd.read_excel(file_path, skiprows=6, header=1, skipfooter=2, engine='openpyxl')
        dfs.append(df)
    print(f"[INFO]   [{ticker}] Đọc {len(dfs)} file(s).")

    key_column = 'CHỈ TIÊU'
    result_df = dfs[0]
    for df in dfs[1:]:
        result_df = pd.merge(result_df, df, on=key_column, how='outer', suffixes=('', '_new'))

    # Drop duplicated columns safely generated across different periods (_new, .1, .2)
    drop_cols = [c for c in result_df.columns if c.endswith('_new') or '.1' in c or '.2' in c]
    result_df = result_df.drop(columns=drop_cols, errors='ignore')

    # Clean CHỈ TIÊU
    result_df[key_column] = result_df[key_column].str.strip().str.lower()
    return result_df


def build_pivot_table(result_df):
    unpivot_table = pd.melt(result_df, id_vars={'CHỈ TIÊU'}, var_name='Year', value_name='Value')
    pivot_table = pd.pivot_table(
        unpivot_table, values='Value', index='Year', columns='CHỈ TIÊU', aggfunc='sum'
    )
    pivot_table = pivot_table.reset_index()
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
    df['Year'] = df['Year'].astype(str).str.replace('9M ', '', regex=False).str.strip()
    df['DateKey'] = (df['Year'] + '0930').astype(int) 
    df['PeriodTypeID'] = 7 
    return df
  
def build_fact_table(pivot_table, dim_indicator, dim_company, ticker, date_fn):
    match = dim_company.loc[dim_company['Ticker'] == ticker]
    if match.empty:
        print(f"[WARNING]   Ticker '{ticker}' không tìm thấy trong Dim_Company, bỏ qua.")
        return None
    company_id = match['CompanyID'].values[0]

    # --- LỌC CỘT HỢP LỆ ---
    valid_cols = [col for col in PIVOT_COLUMNS_LIST if col in pivot_table.columns]

    fact_temp = pd.melt(
        pivot_table,
        id_vars='Year',
        value_vars=valid_cols,  # <--- Đưa valid_cols vào đây
        var_name='CHỈ TIÊU',
        value_name='Value',
    )
    fact_temp = fact_temp.rename(columns={'Value': 'Value_VND', 'CHỈ TIÊU': 'IndicatorName'})
    
    dim_ind = dim_indicator.copy()
    dim_ind['IndicatorName'] = dim_ind['IndicatorName'].str.lower().str.strip()
    fact_temp['IndicatorName'] = fact_temp['IndicatorName'].str.lower()
    
    fact_temp = pd.merge(fact_temp, dim_ind, on='IndicatorName', how='left')
    fact_temp = fact_temp[['Year', 'IndicatorID', 'Value_VND']].copy()
    
    fact_temp = date_fn(fact_temp)
    fact_temp['ConsolidationStatusID'] = 1
    fact_temp['AuditStatusID']         = 1
    fact_temp['CompanyID']             = company_id
    
    # ID DÀNH RIÊNG CHO KQKD
    fact_temp['IncomeStatementID']     = fact_temp.index + 1
    
    return fact_temp[FACT_COLUMNS].copy()

def process_period(main_folder, dim_company, dim_indicator, date_fn, period_label):
    print(f"{'='*55}")
    print(f"[INFO] Bắt đầu xử lý kỳ: {period_label.upper()}")
    print(f"[INFO] Folder: {main_folder}")
    print(f"{'='*55}")

    if not os.path.exists(main_folder):
        print(f"[ERROR] Folder không tồn tại: {main_folder}")
        return None

    t_start   = time.time()
    all_facts = []
    tickers   = [d for d in os.listdir(main_folder) if os.path.isdir(os.path.join(main_folder, d))]
    print(f"[INFO] Tìm thấy {len(tickers)} công ty.")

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
            print(f"[INFO]   [{ticker}] OK — {len(fact_df):,} rows")

        except Exception as e:
            print(f"[ERROR]   [{ticker}] LỖI: {e}")

    if not all_facts:
        print(f"[WARNING] Không có dữ liệu nào cho kỳ {period_label}.")
        return None

    combined = pd.concat(all_facts, ignore_index=True)
    combined['IncomeStatementID'] = combined.index + 1

    elapsed = time.time() - t_start
    print(f"[INFO] Hoàn thành {period_label.upper()}: {len(combined):,} rows tổng | {elapsed:.1f}s")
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

    print("\n[INFO] Xuất file CSV từng kỳ...")
    for df, key in [(result_year, 'year'), (result_quarter, 'quarter'), (result_month6, 'month6'), (result_month9, 'month9')]:
        if df is not None:
            out_path = os.path.join(OUTPUT_FOLDER, OUTPUT_FILES[key])
            df.to_csv(out_path, index=False)
            print(f"[INFO]   Saved: {out_path} ({len(df):,} rows)")

    all_periods = [df for df in [result_year, result_quarter, result_month6, result_month9] if df is not None]
    if all_periods:
        df_final = pd.concat(all_periods, ignore_index=True)
        # Reset ID again for the final combined master dataset
        df_final['IncomeStatementID'] = df_final.index + 1
        out_path = os.path.join(OUTPUT_FOLDER, OUTPUT_FILES['final'])
        df_final.to_csv(out_path, index=False)
        print(f"[INFO]   Saved FINAL: {out_path} ({len(df_final):,} rows)")

    total_elapsed = time.time() - total_start
    print(f"\n[INFO] Hoàn thành toàn bộ quy trình! Tổng thời gian: {total_elapsed:.1f}s")

if __name__ == '__main__':
    main()
