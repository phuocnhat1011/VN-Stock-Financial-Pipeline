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
    'year':    '3. YEAR - LCTT/',
    'quarter': '6. QUARTER - LCTT/',
    'month6':  '9. 6 MONTHS - LCTT/',
    'month9':  '12. 9 MONTHS - LCTT',
}

OUTPUT_FILES = {
    'year':    'LCTT_Year_combined_fact_table.csv',
    'quarter': 'LCTT_Quarter_combined_fact_table.csv',
    'month6':  'LCTT_6Months_combined_fact_table.csv',
    'month9':  'LCTT_9Months_combined_fact_table.csv',
    'final':   'LCTT_Final_combined_fact_table.csv',
}

FACT_COLUMNS = [
    'CashFlowID', 'CompanyID', 'DateKey',
    'IndicatorID', 'PeriodTypeID', 'ConsolidationStatusID',
    'AuditStatusID', 'Value_VND',
]

PIVOT_COLUMNS_LIST = [
    'lưu chuyển thuần từ hoạt động kinh doanh chứng khoán',
    'lợi nhuận từ hoạt động kinh doanh trước thay đổi vốn lưu động',
    'lợi nhuận trước thuế',
    'điều chỉnh cho các khoản',
    'khấu hao tài sản cố định',
    'phân bổ lợi thế thương mại',
    'các khoản dự phòng',
    'lãi, lỗ chêch lệch tỷ giá hối đoái chưa thực hiện',
    'chi phí phải trả, chi phí trả trước',
    'lãi, lỗ hoạt động đầu tư',
    'chi phí lãi vay',
    'dự thu tiền lãi',
    'các khoản điều chỉnh khác',
    'tăng các chi phí tiền tệ',
    'lỗ đánh giá giá trị các tài sản tài chính ghi nhận thông qua lãi/lỗ fvtpl',
    'lỗ đánh giá giá trị các công nợ tài chính ghi nhận thông qua kqkd',
    'lỗ đánh giá giá trị các công cụ tài chính phái sinh',
    'lỗ từ thanh lý các tài sản tài chính sẵn sàng để bán',
    'suy giảm giá trị của các tài sản tài chính sẵn sàng để bán',
    'lỗ suy giảm giá trị các khoản đầu tư nắm giữ đến ngày đáo hạn',
    'lỗ suy giảm giá trị các khoản cho vay',
    'lỗ về ghi nhận chêch lệch đánh giá theo giá trị hợp lý tài sản tài chính sẵn sàng để bán afs khi phân loại lại',
    'lỗ đánh giá giá các công cụ tài chính phát sinh cho mục đích phòng ngừa rủi ro',
    'lỗ từ thanh lý tscđ',
    'suy giảm giá trị của các tài sản cố định, bđsđt',
    'chi phí dự phòng suy giảm giá trị các khoản đầu tư tài chính dài hạn',
    'lỗ từ thanh lý các khoản đầu tư vào công ty con và công ty liên doanh, liên kết',
    'lỗ khác',
    'giảm các doanh thu phi tiền tệ',
    'lãi đánh giá giá trị tài sản tài chính ghi nhận thông qua lãi/lỗ fvtpl',
    'lãi đánh giá giá trị các công nợ tài chính thông qua kết quả kinh doanh',
    'lãi từ thanh lý các tài sản tài chính sẵn sàng để bán khi phân loại lại',
    'hoàn nhập suy giảm giá trị của các tài sản tài chính sẵn sàng để bán',
    'lãi về ghi nhận chêch lệch đánh giá theo giá trị hợp lý tài sản tài chính sẵn sàng để bán afs khi phân loại lại',
    'lãi đánh giá giá trị các công cụ tài chính phái sinh cho mục đích phòng ngừa',
    'lãi từ thanh lý các khoản cho vay và phải thu',
    'hoàn nhập chi phí dự phòng',
    'lãi từ thanh lý tài sản cố định, bđsđt',
    'lãi từ thanh lý các khoản đầu tư vào công ty con và công ty liên doanh, liên kết',
    'lãi khác',
    'thay đổi tài sản và nợ phải trả hoạt động',
    'tăng/giảm tài sản tài chính ghi nhận thông qua lãi lỗ',
    'tăng/giảm các khoản đầu tư giữ đến ngày đáo hạn',
    'tăng/giảm các khoản cho vay',
    'tăng/giảm tài sản tài chính sẵn sàng để bán afs',
    'tăng/giảm các tài sản khác',
    'tăng/giảm các khoản phải thu bán các tài sản tài chính',
    'tăng/giảm vay và nợ thuê tài sản tài chính',
    'tăng/giảm vay tài sản tài chính',
    'tăng/giảm trái phiếu chuyển đổi - cấu phần nợ',
    'tăng/giảm trái phiếu phát hành',
    'tăng/giảm vay quỹ hỗ trợ thanh toán',
    '(-) tăng, (+) giảm phải thu bán các tài sản tài chính ghi nhận thông qua lãi/lỗ fvtpl',
    '(-) tăng, (+) giảm phải thu và dự thu cổ tức, tiền lãi các tài sản tài chính',
    '(-) tăng, (+) giảm các khoản phải thu các dịch vụ ctck cung cấp',
    '(-) tăng, (+) giảm các khoản phải thu về lỗi giao dịch các tstc',
    '(-) tăng, (+) giảm các khoản phải thu khác',
    '(-) tăng, (+) giảm chi phí phải trả (không bao gồm chi phí lãi vay)',
    '(+) tăng, (-) giảm phải trả cho người bán',
    '(+) tăng, (-) giảm phải trả tổ chức phát hành chứng khoán',
    '(+) tăng, (-) giảm các khoản trích nộp phúc lợi nhân viên',
    '(+) tăng, (-) giảm thuế và các khoản phải nộp nhà nước',
    '(+) tăng, (-) giảm phải trả người lao động',
    '(+) tăng, (-) giảm phải trả về lỗi giao dịch các tài sản tài chính',
    '(+) tăng, (-) giảm phải trả khác',
    '(+) tăng, (-) giảm thuế tndn ctck đã nộp',
    'tăng/giảm hàng tồn kho',
    'tăng/giảm chi phí trả trước',
    'tăng/giảm chứng khoán kinh doanh',
    'tiền lãi vay đã trả',
    'tiền thu khác từ hoạt động kinh doanh',
    'tiền chi khác cho hoạt động kinh doanh',
    'lưu chuyển từ hoạt động đầu tư',
    'tiền chi để mua sắm, xây dựng tscđ và các tài sản dài hạn khác',
    'tiền thu từ thanh lý, nhượng bán tscđ và các tài sản dài hạn khác',
    'tiền chi cho vay, mua các công cụ nợ của đơn vị khác',
    'tiền thu hồi cho vay, bán lại các công cụ nợ của đơn vị khác',
    'tiền chi đầu tư góp vốn vào đơn vị khác',
    'tiền thu hồi đầu tư vào đơn vị khác',
    'tiền thu lãi cho vay, cổ tức và lợi nhuận được chia',
    'lưu chuyển thuần từ hoạt động tài chính',
    'tiền thu từ phát hành cổ phiếu, nhận vốn góp của chủ sở hữu',
    'tiền chi trả vốn góp cho các chủ sở hữu, mua lại cổ phiếu của doanh nghiệp đã phát hành',
    'tiền vay ngắn hạn, dài hạn nhận được',
    'tiền vay quỹ hỗ trợ thanh toán',
    'tiền vay khác',
    'tiền chi trả nợ gốc vay',
    'tiền chi trả gốc vay quỹ hỗ trợ thanh toán',
    'tiền chi trả nợ gốc vay tài sản tài chính',
    'tiền chi trả gốc nợ vay khác',
    'tiền chi trả nợ thuê tài chính',
    'cổ tức, lợi nhuận đã trả cho chủ sở hữ',
    'lưu chuyển tiền thuần trong kỳ',
    'tiền và các khoản tương đương tiền đầu kỳ',
    'tiền mặt, tiền gửi ngân hàng đầu kỳ',
    'các khoản tương đương tiền',
    'ảnh hưởng của thay đổi tỷ giá hối đoán quy đổi ngoại tệ',
    'tiền và các khoảng tương đương tiền cuối kỳ'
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
        
        # Filter for Cash Flow Statement (LCTT)
        dim_indicator = dim_indicator.loc[dim_indicator['ReportType'] == 'LCTT']
        
        dim_period = pd.read_excel(
            os.path.join(dim_folder, 'Dim_PeriodType.xlsx'), sheet_name='Trang tính1')
        dim_audit = pd.read_excel(
            os.path.join(dim_folder, 'Dim_AuditStatus.xlsx'), sheet_name='Trang tính1')
        
        print(f"[INFO]   Dim_Company    : {len(dim_company)} rows")
        print(f"[INFO]   Dim_Indicator  : {len(dim_indicator)} rows (filtered LCTT)")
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

    # Drop duplicate columns
    dup_cols = [c for c in result_df.columns if c.endswith('_new')]
    result_df = result_df.drop(columns=dup_cols)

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
    df['Year']         = df['Year'].str.replace('9M ', '', regex=False)
    df['DateKey']      = (df['Year'] + '0930').astype(int)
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
    
    # ID DÀNH RIÊNG CHO LCTT
    fact_temp['CashFlowID']            = fact_temp.index + 1
    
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
    # Resetting the ID for the fully concatenated dataframe
    combined['CashFlowID'] = combined.index + 1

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
        df_final['CashFlowID'] = df_final.index + 1
        out_path = os.path.join(OUTPUT_FOLDER, OUTPUT_FILES['final'])
        df_final.to_csv(out_path, index=False)
        print(f"[INFO]   Saved FINAL: {out_path} ({len(df_final):,} rows)")

    total_elapsed = time.time() - total_start
    print(f"\n[INFO] Hoàn thành toàn bộ quy trình! Tổng thời gian: {total_elapsed:.1f}s")

if __name__ == '__main__':
    main()
