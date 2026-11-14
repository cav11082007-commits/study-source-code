from vnstock_data import Market
from tabulate import tabulate
from colorama import Fore, Style, init

# Khởi tạo colorama để tự động reset màu sau mỗi dòng
init(autoreset=True)

mkt = Market()

print(f"\n{Fore.CYAN}{Style.BRIGHT}=== ĐANG TẢI DỮ LIỆU VNSTOCK... ===\n")

# 1. Lấy dữ liệu lịch sử
df_ohlc = mkt.equity("VIC").ohlcv(start="2026-02-01", end="2026-03-01")

# 2. Xử lý dữ liệu và thêm màu sắc cho trực quan
table_data = []
headers = ["Ngày", "Mở cửa", "Cao nhất", "Thấp nhất", "Đóng cửa", "Khối lượng", "Trạng thái"]

# Lấy 10 dòng gần nhất cho đỡ rối mắt
for _, row in df_ohlc.tail(10).iterrows():
    # Định dạng ngày tháng
    date_str = row['time'].strftime('%Y-%m-%d') if hasattr(row['time'], 'strftime') else str(row['time'])
    
    open_p = row['open']
    close_p = row['close']
    
    # Tính toán xem ngày hôm đó tăng hay giảm để tô màu
    if close_p > open_p:
        color = Fore.GREEN     # Tăng thì màu Xanh lá
        status = "▲ TĂNG"
    elif close_p < open_p:
        color = Fore.RED       # Giảm thì màu Đỏ
        status = "▼ GIẢM"
    else:
        color = Fore.YELLOW    # Bằng nhau thì màu Vàng (Tham chiếu)
        status = "■ ĐỨNG GIÁ"
        
    # Tạo hàng dữ liệu đã được nhuộm màu
    colored_row = [
        f"{Fore.BLUE}{date_str}",
        f"{open_p:,.0f}",
        f"{row['high']:,.0f}",
        f"{row['low']:,.0f}",
        f"{color}{Style.BRIGHT}{close_p:,.0f}", # Nhấn mạnh giá đóng cửa
        f"{Fore.MAGENTA}{row['volume']:,}",     # Khối lượng màu hồng tím
        f"{color}{status}"
    ]
    table_data.append(colored_row)

# 3. In ra màn hình dạng bảng xịn sò (giao diện 'fancy_grid')
print(f"{Fore.YELLOW}{Style.BRIGHT}BẢNG THỐNG KÊ GIÁ LỊCH SỬ MÃ VIC:")
print(tabulate(table_data, headers=headers, tablefmt="fancy_grid", stralign="center", numalign="right"))