# Bàn giao phiên Traceroute thay thế

**Nhu Kei phụ trách phiên mới.** Capture Wi-Fi cũ vẫn là bằng chứng cho bản báo cáo đang review. File này khớp SHA-256 trong manifest, nhưng riêng phần dữ liệu của nó trong ZIP đã chiếm 236.902.021 byte. Quy trình 3.3 yêu cầu một capture liên tục trên interface đang sử dụng, để trống capture filter, chạy xong UDP rồi mới chạy ICMP và dừng ngay sau phép đo thứ hai.

## Chuẩn bị trước khi bấm capture

1. Dùng Ubuntu trong WSL 2 trên máy thực hiện thí nghiệm. Tạm dừng tải xuống, đồng bộ hay cập nhật đang chạy trong Ubuntu. Xem interface và IP nguồn của tuyến thật bằng `ip -4 route get 8.8.8.8`. Ghi tên sau `dev` và địa chỉ sau `src`. Dùng interface đó bên trong Ubuntu để thu cả gói TTL 1 và phản hồi từ gateway WSL. Đề cho phép thêm `-n` để bỏ tra cứu ngược.
2. Kiểm tra công cụ bằng `command -v traceroute dumpcap script`, `traceroute --version` và `sudo dumpcap -D`. Nếu thiếu, cài trước lúc capture bằng `sudo apt update && sudo apt install traceroute wireshark-common util-linux`. Dùng hai terminal Ubuntu cùng distro.
3. Trong terminal **A**, tạo thư mục riêng và mở Wireshark capture engine. Lệnh sau ghi pcapng bằng tài khoản hiện tại. Không đặt `-f`, không giới hạn số packet, thời gian hoặc snap length. Sao chép đường dẫn do `pwd` in ra cho terminal B.

```bash
run_dir=$(mktemp -d "$HOME/traceroute-group3-XXXXXXXX")
cd "$run_dir" || exit
pwd
iface=$(ip -4 route get 8.8.8.8 | awk '{for(i=1;i<=NF;i++) if($i=="dev"){print $(i+1); exit}}')
ip -4 route get 8.8.8.8
sudo -v
sudo dumpcap -i "$iface" -F pcapng -w - > traceroute.pcapng 2>dumpcap.log
```

Thay cho dumpcap, có thể mở Wireshark trong Ubuntu, chọn đúng interface ở trên, để trống capture filter và lưu toàn bộ session dưới cùng tên. Chỉ dùng **một** cách ghi.

## Ghi console và chạy hai lệnh

Trong terminal **B**, chuyển vào đúng thư mục mới. Chạy `sudo -v` trước để nhập mật khẩu ngoài transcript. Dùng các lệnh sau; dòng UDP cần chạy xong trước dòng ICMP. Nếu mạng khác làm thay đổi ICMP type/code, số hop, cổng hoặc có dòng `*`, giữ nguyên kết quả.

```bash
sudo -v
script -q -e -f console.txt
cat /etc/os-release
uname -r
traceroute --version
ip -4 route get 8.8.8.8
traceroute -n -p 53 8.8.8.8
sudo traceroute -n -I 8.8.8.8
exit
```

Ngay khi terminal B hiện lại dấu nhắc, nhấn **Ctrl+C một lần trong A** và đợi dumpcap kết thúc. Trong A, chạy `cat dumpcap.log`, `wc -c traceroute.pcapng`, `sha256sum traceroute.pcapng` và `capinfos traceroute.pcapng` nếu đã cài capinfos. Mở lại **file đầy đủ** bằng Wireshark. Nếu cần thử trước, dùng thư mục riêng cho lần thử và cho lần thu chính thức.

## Kiểm chứng và cập nhật Part 3

- **Experiment 10.** Lập bảng sáu probe đầu từ capture mới. Kiểm tra IP nguồn, TTL, từng cặp cổng, payload, số probe mỗi TTL, số probe trước phản hồi đầu tiên và TTL ngay trước phản hồi. Dùng display filter `dns` để xem probe nào được giải mã DNS; ghi riêng những PTR thông thường nếu có.
- **Experiment 11.** Chụp source, type/code và nội dung gói gốc được trích trong phản hồi của **hop 1 và hop 3**. Ghép một probe–reply và đối chiếu RTT với đúng dòng console. Kiểm tra một hop `* * *` nếu có, tra cả type 3 lẫn type 11 theo đúng tuple hoặc ID/sequence; chụp kết quả kể cả khi bộ lọc khớp 0 frame. Đối chiếu hop có nhiều router nếu xuất hiện. Ghi rõ tình huống vắng mặt khi thực tế khác đề minh họa.
- **Experiment 12.** Chụp các Echo Request liên tiếp và phản hồi ở đích nếu có. Kiểm tra type/code, ID, sequence, TTL, số hop và điều kiện kết thúc.
- **Experiment 13.** Tính lại số hop hiển thị, hop phản hồi cuối, số dòng toàn dấu sao, số probe đã gửi và cách kết thúc cho từng lệnh. Phân biệt số dòng in với số probe thực sự quan sát. Viết lại phần giải thích theo kết quả mới.
- Đổi **toàn bộ** frame, timestamp, RTT, bảng, ảnh, caption, console, CSV, manifest và SHA-256 của Part 3 sang cùng phiên. Một phép đo mới không có ánh xạ frame một-một với lần cũ. Giữ ảnh gốc và đánh dấu trên bản sao. Nếu đóng góp lên GitHub, chỉ đưa tài liệu và ảnh đã kiểm tra.
- Bàn giao riêng `traceroute.pcapng`, `console.txt`, `dumpcap.log` và SHA-256 cho trưởng nhóm. Thử ZIP đủ ba file với PDF vừa cập nhật; mục tiêu dưới 19.000.000 byte, giới hạn Moodle 20.000.000 byte. Nếu ZIP vẫn lớn, tìm tiến trình gây lưu lượng và thu một phiên đầy đủ mới trong thư mục khác.

Phương án dự phòng là xin giảng viên chấp thuận bằng văn bản một định dạng hoặc kênh nộp thay thế trước khi dùng. Export các gói hiển thị sẽ bỏ traffic của phiên và đổi frame numbers; bản tích hợp hiện tại dùng nguyên capture gốc.
