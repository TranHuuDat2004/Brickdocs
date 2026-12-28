---
name: tach-trang-huong-dan
description: Tách sách hướng dẫn lắp ráp (Sluban, LEGO, gạch lắp...) dạng PDF bị ghép thành một hay vài trang dài ngoằng thành từng trang riêng, không nén lại ảnh. Dùng mỗi khi người dùng gửi PDF trang rất cao, nói "tách trang", "cắt cuốn này", "cắt thêm mấy cuốn", "trang dài ơi là dài", hoặc gửi file mã kiểu M38-B0105, B1151, kể cả khi không nhắc tới skill. Không dùng cho PDF đã chia trang bình thường.
---

# Tách trang sách hướng dẫn

1. Chạy (cần `pypdf`, `numpy`, `Pillow`, `pdftoppm`):

   ```bash
   python3 scripts/tach_trang.py /đường/dẫn/*.pdf -o /mnt/user-data/outputs
   ```

2. Kiểm tra bằng ảnh thu nhỏ trước khi giao, vì script chỉ đoán theo điểm ảnh:

   ```bash
   pdftoppm -r 20 -png -cropbox FILE_tach_trang.pdf s && montage s-*.png -tile 8x -geometry +4+4 -background blue m.png
   ```

   Xem `m.png`: không bước nào bị cắt đôi, không trang nào còn dính hai trang.

3. Nếu sai, tìm số trang nhỏ trong mỗi trang dài rồi chạy lại riêng file đó với `--parts N`. `--parts` chỉ đúng khi các trang cao bằng nhau. Nếu chúng không bằng nhau, tự xem ảnh và xác định mép cắt.

## Hai kiểu đã gặp

- Sách M38-B01xx: một trang dài, có đường kẻ đen giữa các bước. Bìa và trang cuối có thể thấp hơn các trang giữa.
- Sách B115x: hai trang dài, mỗi trang chia đều 32 phần.

File vốn đã là một trang bình thường (như M38-B0111) thì để nguyên.

## Trả lời

Báo ngắn gọn số trang mỗi cuốn và cuốn nào không cần cắt.
