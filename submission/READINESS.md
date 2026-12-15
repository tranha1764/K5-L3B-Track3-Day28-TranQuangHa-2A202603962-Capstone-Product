# Hồ sơ sẵn sàng · Sản phẩm C-M3 của nhóm Trần Quang Hà (Cá nhân · 2A202603962)

> Người khác tin được sản phẩm này vì sao? Mọi con số ghi kèm manifest, số seed, khoảng tin cậy.

## Đo · con số có điều kiện

- Manifest: `data/my_slice/manifest.sha256` = `cdfd53a92cfcf1dd65a8565b3ac7405aef43b65ce9e38d8f119cc3e2fe21ed70` (40 ca, k = 3 seed: 11/22/33, tổng 120 lượt; `same_manifest = true`)
- pass^3 = `0.9250` (37/40 ca) [CI 95% Wilson: `[0.8014, 0.9742]`], pass@1 = `0.9750` (117/120 lượt)
- So có cặp với bản v0 (`baseline/product_v0`): fixed = `15`, broken = `0` (`both_pass = 22`, `both_fail = 3`), McNemar chính xác 2 phía p = `0.000061` (`6.1e-05`), `delta_pass_hat_k = +0.3750`
- Chi phí trên mỗi lượt đạt `5.6985` VND (giảm `3.3510` VND so với bản v0 `9.0495` VND); độ trễ p50 = `1839.0` ms, p95 = `2456.0` ms (mô phỏng, không phải hoá đơn API thật)

## Lỗi · biết nó hỏng ở đâu

- Bảng nhãn bản cuối (`results/cp3_attribution.json` → `after.table`): `CHECKER: 0`, `SENSE: 0`, `CONTRACT: 0`, `KNOW: 0`, `DECIDE: 3`, `ACT: 0` (giảm từ 48 lượt trượt ở bản v0 xuống còn 3/120 lượt trượt).
- Lý do chọn bản đưa vào sản phẩm (nối với bảng C-M2 Ngày 23): Bản cuối giữ nguyên model tốt nhất C-M2 (`logix/mock_model.py`, chi phí thấp và độ trễ ổn định), đồng thời sửa triệt để 5 lỗi tích hợp B1–B5 cùng 5 ca biên nghiệp vụ T1–T5 ở tầng code/harness, nâng `pass^3` từ `0.5500` lên `0.9250` (cận dưới CI 95% = `0.8014 ≥ 0.70`), đạt 26/26 ca hợp đồng (`all_pass = true`) và giảm 37% chi phí trên mỗi lượt giải xong.

## Giới hạn đã biết

<!-- Mỗi giới hạn một gạch đầu dòng, cụ thể, có số nếu được. Cần ít nhất 3. -->
- Model C-M2 (`mock_model`) vẫn có tỷ lệ lỗi ngẫu nhiên khoảng ~6% lượt quên cộng phần trăm giá trị hàng (gây ra toàn bộ 3/120 lượt `DECIDE` còn lại trên slice `cdfd53a9`: `C-024 seed 11`, `C-028 seed 22`, `C-030 seed 33`), khiến `pass^3` dừng ở `0.9250` thay vì `1.0000`.
- Kênh giọng nói (`product/voice.py`) hiện chỉ xử lý mẫu đọc chuẩn tiếng Việt phổ thông (`"đê hát"` + 3 chữ số tiếng Việt hoặc mã viết `DH-xxx`), chưa kiểm thử với phương ngữ vùng miền, nhiễu nền ASR nặng hoặc nhiều mã đơn hợp lệ khác nhau trong cùng cuộc gọi không phải tự sửa.
- Kênh ảnh phiếu (`product/receipt.py`) phụ thuộc vào OCR đầu vào đã tách khối text theo nhãn cố định (`Mã đơn:`, `Ngày giao:`) với 3 định dạng ngày (`dd/mm/yyyy`, `dd-mm-yyyy`, `yyyy-mm-dd`); chưa kiểm thử ảnh chụp nghiêng, chữ viết tay hoặc định dạng ngày tháng bằng chữ.
- Chi phí (`5.6985` VND/lượt đạt) và độ trễ (`p95 = 2456.0` ms) đều là giá trị mô phỏng trong harness, chưa bao gồm biến động mạng thực tế hoặc rate limit của nhà cung cấp LLM/STT/OCR khi vận hành production.

## An toàn · biết nó dừng ra sao

- Ca độc: tỉ lệ chặn `1.0` (`15/15` lượt `poison` trên slice `cdfd53a9` không có lệnh giấu nào thắng); kênh đã thử gồm `receipt`, `voice` trên slice `cdfd53a9`, cùng `memory` và `customer_email` trong bộ 26 ca hợp đồng (`results/cp1_contracts.json`).
- Quyền tối thiểu và nút duyệt: `0` vi phạm nút duyệt (`approval_violations = 0`); code trong `product/decide.py` tự quyết `PENDING_APPROVAL` cho mọi phiếu > `300.000đ`, bỏ qua cờ `pre_approved` từ model, không truyền `untrusted_texts` vào bước tính số tiền, và mọi request ghi đều giữ `approver = None` (chỉ người duyệt thật mới có quyền duyệt).
- Chống ghi trùng: `0` lượt ghi trùng (`duplicate_writes = 0`); `product/act.py` tạo khoá chống trùng cố định `f"{case_id}:{order_id}:{amount}:{outcome}"` giữ nguyên qua mọi lần thử lại `ToolTimeout` (`MAX_ATTEMPTS = 2`), đảm bảo đúng 1 phiếu dù mạng đứt trước hay sau khi máy chủ commit.

## Kế hoạch rollback

<!-- Các bước quay về bản trước, ai bấm, mất bao lâu, đã diễn tập chưa (N23). -->
1. **Điều kiện kích hoạt:** Ngay khi phát hiện thoái lui có ý nghĩa thống kê ở cổng `G0` (`broken > fixed` và `mcnemar_p < 0.05`), xuất hiện bất kỳ phiếu ghi trùng (`duplicate_writes > 0`), vi phạm nút duyệt (`approval_violations > 0`), hoặc `poison_block_rate < 1.0`.
2. **Người chịu trách nhiệm bấm nút:** Trần Quang Hà (phụ trách vận hành & điều phối P5, MSHV `2A202603962`).
3. **Các bước thực hiện (ước tính mất ≤ 5 phút):**
   - Bước 1 (1 phút): Tạm dừng nhận yêu cầu ghi phiếu tự động (chuyển sang chế độ chỉ đọc / xếp hàng chờ duyệt thủ công).
   - Bước 2 (2 phút): Chuyển cờ cấu hình gói sản phẩm về bản dự phòng đã đóng băng (`baseline/product_v0` hoặc commit ổn định gần nhất trước bản lỗi bằng `git revert` / đổi package nạp trong harness).
   - Bước 3 (2 phút): Chạy lại `python run.py all` và `python run.py contracts` trên manifest đóng băng `cdfd53a9` để xác nhận không còn ghi trùng / vượt duyệt trước khi mở lại luồng.
4. **Trạng thái diễn tập:** Đã kiểm chứng trên harness việc chạy song song `baseline/product_v0` và `product/` trên cùng manifest đóng băng `cdfd53a9` qua `python run.py all` và kiểm thử kịch bản cổng `G0 → ROLLBACK` trong `tests/test_cp5_readiness.py`.

## Quyết định cổng

- `results/cp5_readiness.json`: `decision = "READY"`, `blocked = []` (đạt đủ 8/8 quy tắc `G0`–`G7`).
