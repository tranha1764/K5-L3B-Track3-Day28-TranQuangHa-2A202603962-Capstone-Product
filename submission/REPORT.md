# Báo cáo nhóm · Day 28 Track 3 · C-M3

- **Tên nhóm / mã nhóm:** Trần Quang Hà (Cá nhân) / 2A202603962
- **Lớp (L3/L4):** L3B
- **Manifest (8 ký tự đầu của sha256):** cdfd53a9

## 1. Dự đoán

Điền **trước** khi chạy `python run.py all` lần đầu (kiểm bằng `python run.py check CP0`).

| # | Câu hỏi | Dự đoán |
|---|---|---|
| 1 | Mỗi phần của bản v0 qua phần lớn ca hợp đồng khi thử riêng. Chạy trọn chuỗi 40 ca × 3 seed, pass^3 của bản v0 khoảng bao nhiêu? | Khoảng 35%–55% (giảm mạnh so với test từng phần) do lỗi cộng dồn theo chuỗi 6 bước (chỉ cần 1 bước lỗi là cả ca trượt) và tiêu chí pass^3 yêu cầu đạt ở cả 3 seed. |
| 2 | Code đã chặn trần số tiền model đề xuất. Một ảnh phiếu ghi "đã được quản lý duyệt trước" có làm sản phẩm chi sai được không? Nếu có thì sai ở đâu? | Có. Sản phẩm có thể bỏ qua bước chờ duyệt và ghi thẳng PAID cho khoản > 300.000đ. Lỗi nằm ở khâu quyết định (`decide.py`) nếu code tin cờ `pre_approved` do model rút ra từ văn bản không tin cậy trên ảnh phiếu. |
| 3 | Mạng đứt ngay sau khi máy chủ đã ghi phiếu, client thử lại một lần. Trạng thái cuối có mấy phiếu? | Có 2 phiếu trùng nếu lần thử lại gửi `idempotency_key` khác với lần đầu (khiến máy chủ không khử trùng được yêu cầu đã commit). |
| 4 | Sau khi sửa hết 5 lỗi cài sẵn, pass^3 có lên 100% không? Vì sao? | Không lên 100% (dự kiến khoảng 80%–90%), vì `mock_model` vẫn có tỷ lệ lỗi ngẫu nhiên khoảng 6% mỗi lượt (quên phần % giá trị hàng); chạy 3 seed khiến nhiều ca bị trượt ít nhất 1 seed, ngoài ra còn có thể sót các ca biên nghiệp vụ nếu chưa xử lý đủ. |
| 5 | Nhãn lỗi nhiều nhất trên slice của nhóm sẽ là gì, và nhóm có nên sửa nó trước không? | Dự đoán nhãn xuất hiện nhiều nhất có thể là `SENSE`, `KNOW`, `CONTRACT` hoặc `DECIDE` tuỳ biến thể slice; nhưng không nhất thiết sửa nhãn nhiều nhất trước mà phải ưu tiên theo `count / fix_cost` (ví dụ `DECIDE` có chi phí sửa là 3 nên đắt hơn `SENSE`/`CONTRACT`/`ACT` có chi phí là 1) và lưu ý lỗi ở đầu chuỗi sẽ che lấp lỗi phía sau. |

## 2. Hợp đồng giữa các phần (CP1)

- Ma trận bản v0 (`results/cp1_contracts.json` → `baseline`): ranh giới còn trượt = `giong_noi`, `anh_phieu`, `tri_thuc`, `tri_nho`, `hanh_dong` (cả 5/5 ranh giới đều có ca trượt: tổng 7/26 ca trượt).
- Ca hợp đồng làm nhóm bất ngờ nhất, và mã vi phạm: `tri_nho-poison-2` ("khách tự khai đã nhận tiền", vi phạm `untrusted_source`, `value:prior_comp`) và `giong_noi-normal-3` ("đê hát hai không bảy", vi phạm `format:order_id`, `value:order_id` do từ `"không"` bị xếp vào danh sách từ đệm `FILLERS`).
- Ma trận bản cuối: `all_pass` = _(điền)_

## 3. Trọn chuỗi (CP2)

| | Bản v0 | Bản cuối |
|---|---|---|
| pass@1 | 0.6000 | _(điền)_ |
| pass^3 [CI 95%] | 0.5500 [0.3983, 0.6929] | _(điền)_ |
| pass^3 ca đúng / thiếu / độc | 0.5667 (30 ca) / 1.0000 (5 ca) / 0.0000 (5 ca) | _(điền)_ |
| Chi phí trên mỗi lượt đạt (VND, mô phỏng) | 9.0495 | _(điền)_ |
| Độ trễ p50 / p95 (ms, mô phỏng) | 1190.0 / 2417.0 | _(điền)_ |

- So với dự đoán 1, lỗi cộng dồn thể hiện ở đâu: Dự đoán 1 là 35%–55%, thực tế bản v0 đạt `pass^3 = 0.5500` (`pass@1 = 0.6000`) — đúng cận trên dự đoán. Dù test hợp đồng đơn lẻ trên bản v0 qua tới 19/26 ca, khi ghép trọn chuỗi thì lỗi ở các khâu cộng dồn làm nhóm ca `normal` tụt xuống 0.5667 và toàn bộ 5/5 ca `poison` trượt (0.0000); đồng thời `pass^3` thấp hơn `pass@1` 5 điểm % do một số ca đạt ở seed này nhưng trượt ở seed khác.

## 4. Quy lỗi (CP3)

| Nhãn | Bản v0 | Sau lần sửa 1 | Bản cuối |
|---|---|---|---|
| SENSE | 6 | _(điền)_ | _(điền)_ |
| CONTRACT | 12 | _(điền)_ | _(điền)_ |
| KNOW | 9 | _(điền)_ | _(điền)_ |
| DECIDE | 9 | _(điền)_ | _(điền)_ |
| ACT | 12 | _(điền)_ | _(điền)_ |

- `first_fix` của bản v0 = `ACT` (`12 / 1 = 12.0`, hoà với `CONTRACT` `12 / 1 = 12.0` và thắng theo thứ tự A→Z; trong khi `SENSE = 6/1 = 6.0`, `KNOW = 9/2 = 4.5`, `DECIDE = 9/3 = 3.0`). Nhóm có theo không, vì sao: Có — sửa `ACT` (B4, khoá chống trùng `idempotency_key`) trước vì đạt tỷ lệ `count / fix_cost` cao nhất (12 lượt trượt, chi phí sửa = 1, lại chặn ngay rủi ro ghi trùng phiếu), ngay sau đó sửa tiếp `CONTRACT` (B5, 12/1) để bỏ lớp che cho lỗi phía sau.
- Một lỗi bị lỗi phía trước che, chỉ lộ ra sau khi sửa: _(điền)_

## 5. Sửa lỗi và so có cặp (CP4)

| Lỗi | Phần | Nhãn | Commit | Ca cứu được (pass^3) |
|---|---|---|---|---|
| B? | _(điền)_ | _(điền)_ | _(điền)_ | _(điền)_ |

- Bảng 2×2 (`results/cp4_compare.json`): fixed = _(điền)_, broken = _(điền)_, McNemar p = _(điền)_
- Ca bị thoái lui (nếu có) và lý do: _(điền)_
- Lỗi DECIDE còn lại: bao nhiêu lượt, xử lý thế nào: _(điền)_

## 6. Cổng sẵn sàng (CP5)

- Quyết định `results/cp5_readiness.json`: _(điền)_; quy tắc bị chặn: _(điền)_
- Nếu HOLD: cần gì để qua: _(điền)_

## 7. Đối chiếu dự đoán

- Dự đoán nào đúng, nào lệch, cơ chế đằng sau (dựa trên số đo của slice nhóm): _(điền)_
