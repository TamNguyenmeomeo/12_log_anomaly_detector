# 🔍 Ứng dụng Phát hiện Sự cố & Tấn công từ Log File (Log Anomaly Detector)

Ứng dụng phân tích dữ liệu log máy chủ bằng học máy không giám sát (Unsupervised Machine Learning) sử dụng thuật toán **Isolation Forest**. Ứng dụng giúp tự động phát hiện các hành vi bất thường như tấn công dò mật khẩu (brute-force), treo dịch vụ, hoặc lỗi hệ thống nghiêm trọng dựa trên độ trễ và tỷ lệ lỗi.

---

## 🌟 Tính năng chính

*   **Tự động tạo dữ liệu mẫu (Mock Logs):** Tích hợp nút bấm tạo nhanh tệp `system_logs.csv` gồm 1,000 dòng log chứa cả hoạt động bình thường và các lỗi bảo mật/mạng được chèn ngẫu nhiên để thử nghiệm.
*   **Phát hiện bất thường bằng AI:** Sử dụng mô hình học máy Isolation Forest từ thư viện `scikit-learn` để cô lập các điểm dữ liệu dị biệt.
*   **Thanh trượt điều chỉnh độ nhạy:** Cho phép tùy chỉnh tỷ lệ bất thường dự kiến (contamination) ngay trên giao diện để có kết quả chính xác nhất.
*   **Trực quan hóa dữ liệu:** Biểu diễn vùng dữ liệu an toàn (màu xanh) và vùng phát hiện tấn công/sự cố (màu đỏ) trực quan trên đồ thị phân tán.

---

## 💻 Hướng dẫn cài đặt và chạy trên máy cá nhân

### Bước 1: Di chuyển tới thư mục dự án
Mở Terminal/Cmd và di chuyển tới thư mục dự án:
```powershell
cd C:\Users\lenovo\Downloads\Project\12_log_anomaly_detector
```

### Bước 2: Cài đặt các thư viện cần thiết
```bash
pip install -r requirements.txt
```

### Bước 3: Tạo tệp log giả lập để test ứng dụng
```bash
python generate_mock_logs.py
```
*(Bạn cũng có thể tạo file này bằng cách bấm nút trực tiếp trên giao diện web sau khi mở).*

### Bước 4: Khởi chạy Web Dashboard phân tích log
```bash
streamlit run app.py
```
Ứng dụng sẽ tự động mở tại địa chỉ: `http://localhost:8501`.
