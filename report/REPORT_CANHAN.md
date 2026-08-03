# Báo Cáo Cá Nhân — Lab 7: Embedding & Vector Store

**Họ tên:** Nguyễn Đăng Tuyên
**Nhóm:** K4 — Nguyễn Kim Quý, Nguyễn Đăng Tuyên
**Ngày:** 2026-08-03

> **Nộp 1 bản / sinh viên.** Phần nhóm (lựa chọn tài liệu, thiết kế chiến lược, bộ câu hỏi đánh giá, demo) nộp chung 1 bản trong `REPORT_NHOM.md`. Chi tiết thang điểm: `docs/SCORING.md`.

**Tổng điểm phần cá nhân: 60** = Khởi động (5) + Hướng tiếp cận (10) + Hoàn thiện code (30) + Dự đoán độ tương tự (5) + Kết quả truy xuất của tôi (10).

---

## 1. Khởi động (Warm-up) — Cá nhân (5 điểm)

### Độ tương tự Cosine (Cosine Similarity) (Bài tập 1.1)

**Độ tương tự cosine cao (High cosine similarity) nghĩa là gì?**
> Độ tương tự cosine cao nghĩa là hai vector embedding hướng gần giống nhau trong không gian vector. Với một mô hình embedding ngữ nghĩa tốt, điều này thường cho thấy hai đoạn văn bản có nội dung hoặc ý nghĩa gần nhau dù cách diễn đạt có thể khác.

**Ví dụ có độ tương tự CAO:**
- Câu A: Người mua được trả hàng trong vòng 15 ngày.
- Câu B: Khách hàng có thời hạn 15 ngày để yêu cầu hoàn trả.
- Tại sao tương đồng: Hai câu cùng nói về chủ thể người mua, hành động hoàn trả và cùng một thời hạn 15 ngày.

**Ví dụ có độ tương tự THẤP:**
- Câu A: Bao bì hư hỏng thì người mua nên từ chối nhận hàng.
- Câu B: Cách nấu món phở bò truyền thống.
- Tại sao khác: Một câu thuộc chính sách vận chuyển thương mại điện tử, câu còn lại thuộc chủ đề ẩm thực và không có ý nghĩa chung.

**Tại sao độ tương tự cosine (cosine similarity) được ưu tiên hơn khoảng cách Euclid (Euclidean distance) cho text embeddings?**
> Cosine tập trung vào góc giữa hai vector thay vì độ lớn tuyệt đối, nên ít bị ảnh hưởng bởi độ dài hoặc độ lớn của embedding. Điều này phù hợp với mục tiêu so sánh hướng biểu diễn ngữ nghĩa của văn bản hơn là khoảng cách hình học thuần túy.

### Bài toán tính toán Chunking (Bài tập 1.2)

**Tài liệu 10,000 ký tự, chunk_size=500, overlap=50. Bao nhiêu chunks?**
> Phép tính: `ceil((10.000 - 50) / (500 - 50)) = ceil(9.950 / 450) = ceil(22,11)`.
> **Đáp án: 23 chunks.**

**Nếu độ chồng chéo (overlap) tăng lên 100, số lượng chunk thay đổi thế nào? Tại sao muốn độ chồng chéo nhiều hơn?**
> Khi overlap tăng lên 100, số chunk là `ceil((10.000 - 100) / (500 - 100)) = ceil(9.900 / 400) = 25`. Overlap lớn hơn giúp giữ ngữ cảnh nằm ở ranh giới hai chunk, nhưng làm tăng số chunk, dung lượng lưu trữ và lượng tính toán embedding.

---

## 2. Hướng tiếp cận của tôi (My Approach) — Cá nhân (10 điểm)

Giải thích cách tiếp cận của bạn khi lập trình (implement) các phần chính trong gói `src`.

### Các hàm chia nhỏ (Chunking Functions)

**`SentenceChunker.chunk`** — hướng tiếp cận:
> Tôi sử dụng regex `(?<=[.!?])(?:[ \t]+|\r?\n+)` để tách tại khoảng trắng sau dấu kết thúc câu nhưng vẫn giữ dấu câu trong nội dung. Các câu được loại khoảng trắng thừa rồi nhóm theo `max_sentences_per_chunk`; chuỗi rỗng hoặc chỉ chứa khoảng trắng trả về danh sách rỗng.

**`RecursiveChunker.chunk` / `_split`** — hướng tiếp cận:
> Thuật toán thử lần lượt các separator theo mức ưu tiên `\n\n`, `\n`, `. `, khoảng trắng và cuối cùng là cắt ký tự. Base case xảy ra khi đoạn đã không vượt `chunk_size`; đoạn quá lớn được tiếp tục tách bằng separator tiếp theo, còn khi hết separator thì dùng hard split để luôn bảo đảm giới hạn kích thước.

### Lớp EmbeddingStore

**`add_documents` + `search`** — hướng tiếp cận:
> `add_documents` chuẩn hóa mỗi `Document` thành bản ghi gồm id, nội dung, bản sao metadata và embedding, sau đó lưu vào in-memory store và đồng bộ sang ChromaDB nếu thư viện khả dụng. `search` embedding câu truy vấn, tính dot product với các embedding đã chuẩn hóa, sắp xếp điểm giảm dần và trả về tối đa `top_k` kết quả.

**`search_with_filter` + `delete_document`** — hướng tiếp cận:
> `search_with_filter` lọc metadata trước rồi mới tính điểm trên tập ứng viên nhỏ hơn, với điều kiện tất cả cặp khóa–giá trị phải khớp. `delete_document` tìm toàn bộ chunk có cùng `metadata['doc_id']`, xóa các storage id tương ứng khỏi ChromaDB và in-memory store, rồi trả về trạng thái có thực sự xóa được dữ liệu hay không.

### Tác tử KnowledgeBaseAgent

**`answer`** — hướng tiếp cận:
> `answer` truy xuất top-k chunk liên quan, đánh số từng đoạn thành `[Context n]` và đưa chúng vào prompt cùng câu hỏi. Prompt yêu cầu LLM chỉ trả lời dựa trên ngữ cảnh và phải nói không đủ thông tin nếu các chunk không cung cấp căn cứ cần thiết.

---

## 3. Hoàn thiện code (Core Implementation) — Cá nhân (30 điểm)

Vượt qua bộ kiểm thử là điều kiện tính điểm phần này.

### Kết Quả Kiểm Thử (Test Results)

```
..........................................                               [100%]
42 passed in 0.35s
```

**Số lượng bài test vượt qua (pass):** 42 / 42

---

## 4. Dự đoán độ tương tự (Similarity Predictions) — Cá nhân (5 điểm)

| Cặp | Câu A | Câu B | Dự đoán | Điểm thực tế | Đúng? |
|------|-----------|-----------|---------|--------------|-------|
| 1 | Người mua được trả hàng trong vòng 15 ngày. | Khách hàng có thời hạn 15 ngày để yêu cầu hoàn trả. | Cao | 0,8967 | Có |
| 2 | Người bán không được đăng sản phẩm bị cấm. | Sản phẩm vi phạm có thể bị Shopee xóa. | Cao | 0,4498 | Có, nhưng quan hệ gián tiếp |
| 3 | Tiki lưu trữ thông tin cá nhân của khách hàng. | Tiki bảo vệ dữ liệu người dùng trên máy chủ. | Cao | 0,7549 | Có |
| 4 | Shopee hỗ trợ thanh toán khi nhận hàng. | Người mua có thể chọn phương thức COD. | Cao | 0,4584 | Có, nhưng một câu dùng từ viết tắt COD |
| 5 | Bao bì hư hỏng thì người mua nên từ chối nhận hàng. | Cách nấu món phở bò truyền thống. | Thấp | -0,1095 | Có |

**Kết quả nào bất ngờ nhất? Điều này nói gì về cách embeddings biểu diễn ý nghĩa?**
> Cặp 2 và 4 thấp hơn dự đoán dù cùng chủ đề. Hai cặp này không diễn đạt lại trực tiếp: “bị cấm” chỉ dẫn tới khả năng “bị xóa”, còn “COD” là tên viết tắt không xuất hiện trong câu kia. Ngược lại, cặp 1 gần như paraphrase nên đạt 0,8967 và cặp 5 khác hẳn chủ đề có điểm âm. Kết quả cho thấy LocalEmbedder đa ngữ nắm được ngữ nghĩa tổng quát nhưng vẫn nhạy với quan hệ gián tiếp, từ viết tắt và cách diễn đạt.

---

## 5. Kết quả truy xuất của tôi (Competition Results) — Cá nhân (10 điểm)

Chạy **5 câu hỏi đánh giá của nhóm** trên mã nguồn cá nhân của bạn trong gói `src`. **5 câu hỏi này phải trùng với các thành viên cùng nhóm** (xem `REPORT_NHOM.md`).

**Cấu hình thí nghiệm:** `RecursiveChunker(chunk_size=500)`, 386 chunk,
`sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2`, top-3. Năm query
trùng chính xác với `REPORT_NHOM.md` và
`data/k4_ecommerce/benchmark_queries.json`. Câu 2 dùng
`metadata_filter={"customer_role":"seller"}`; câu 4–5 dùng filter theo category
và platform. `bench.py` dùng chế độ extractive để kiểm tra grounding, không giả
vờ đây là câu trả lời do một LLM sinh ra.

| # | Câu hỏi (Query) | Top-1 Chunk truy xuất được (tóm tắt) | Điểm Score | Có liên quan không? (Relevant) | Câu trả lời của Agent (tóm tắt) |
|---|-------|--------------------------------|-------|-----------|------------------------|
| 1 | Thời hạn trả hàng/hoàn tiền? | `shopee-returns-refunds::8` — mốc 15 ngày và ngoại lệ 24 giờ | 0,8084 | Có, rank 1 | Người mua có 15 ngày; thực phẩm tươi sống/đông lạnh là 24 giờ. |
| 2 | Những loại vũ khí nào bị cấm đăng bán? | `shopee-prohibited-products::0` — đối tượng và phạm vi áp dụng | 0,6197 | Không; gold ở `shopee-prohibited-products::7` | Từ chối kết luận vì top-3 không có danh sách vũ khí. |
| 3 | Hư hại khi chuyển hoàn thì người bán khiếu nại trong bao lâu? | `shopee-shipping::36` — mốc 03 ngày và 07 ngày | 0,7175 | Có, rank 1 | Hư hại: 03 ngày; thất lạc: 07 ngày. |
| 4 | Hạn mức Google Pay? | `shopee-payment-methods::9` — điều kiện và hạn mức Google Pay | 0,8080 | Có, rank 1 | Từ 10.000 đến 120.000.000 VNĐ. |
| 5 | Gửi yêu cầu quyền riêng tư tới đâu? | Top-1 là `shopee-privacy::95`; bằng chứng ở chunk 100 và 120 | 0,6916 | Có trong top-3, rank 2–3 | Gửi tới `dpo.vn@shopee.com` hoặc liên kết trong chính sách. |

**Bao nhiêu câu hỏi trả về chunk có liên quan trong top-3?** 4 / 5 với LocalEmbedder.

**Phân tích lỗi:** LocalEmbedder chọn đúng bằng chứng cho bốn câu. Câu 2 vẫn
trượt vì các chunk nói chung về “chính sách cấm”, “người bán” và “phạm vi áp
dụng” được xếp cao hơn mục 4.5 chứa danh sách vũ khí cụ thể. Metadata đã đưa
query về đúng tập tài liệu dành cho seller nhưng chưa đủ chi tiết để chọn section.

### Phân tích theo tiêu chí Checkpoint 6

**Precision ở mức chunk:** `bench.py` kiểm trực tiếp `answer_marker` trong nội dung từng chunk và kết hợp với `expected_doc_id`. Kết quả là 4/5 query có bằng chứng đáp án trong top-3; việc chỉ kiểm tra đúng `doc_id` vẫn sẽ đánh dấu nhầm Q2 vì top-1 đúng tài liệu nhưng sai section.

**Chunk coherence:** Recursive tạo 386 chunk với độ dài trung bình 349,3 ký tự. Các chunk thường giữ được một đoạn ngắn trọn vẹn, nhưng strategy hiện không có overlap và không tự gắn lại heading vào mọi mảnh con, nên section phía sau có thể thiếu ngữ cảnh tiêu đề.

**A/B metadata utility — Query 2 (vũ khí cấm):**

| Nhánh | Số ứng viên | Top-3 `doc_id::chunk_index` | Có answer marker? |
|---|---:|---|---|
| Không filter | 386 | `shopee-prohibited-products::0`, `shopee-shipping::4`, `shopee-prohibited-products::27` | Không |
| Có `customer_role=seller` | 82 | `shopee-prohibited-products::0`, `shopee-prohibited-products::27`, `shopee-listing-rules::48` | Không |

Filter không làm hai kết quả giống nhau: nó loại toàn bộ kết quả buyer/both và
đưa top-3 về các tài liệu của người bán. Tuy vậy, nó vẫn không lấy được
`shopee-prohibited-products::chunk_7`, nên metadata đã giảm nhiễu sai vai trò
nhưng không khắc phục ranking ở mức section.

**Grounding:** Agent benchmark dùng extractive demo để tránh bịa câu trả lời. Q1, Q3 và Q4 có bằng chứng ở rank 1; Q5 có bằng chứng ở rank 2–3 và `chat.py` trích đúng địa chỉ email. Q2 không có marker trong top-3 nên agent từ chối kết luận. Theo rubric, kết quả tự chấm là 7/10: ba câu đúng ở top-1, một câu đúng nhưng không ở top-1, một câu miss.

**Failure case cụ thể:** Query 2 hỏi danh sách vũ khí cấm. Top-1
`shopee-prohibited-products::0` đạt 0,6197 nhưng chỉ nói về đối tượng và phạm vi
áp dụng; bằng chứng thật nằm ở chunk 7, mục 4.5. Đây là trường hợp đúng domain,
đúng `doc_id` nhưng sai section. Các từ chung như “Shopee”, “người bán” và
“chính sách cấm” lấn át các tên thực thể vũ khí. Tôi đề xuất gắn heading mục 4.5
vào mọi mảnh con và hybrid rerank theo các từ khóa `súng`, `vũ khí`, `dao`,
`cung nỏ`.

**Tệp bằng chứng tái lập:** `report/benchmark_results.json` lưu toàn bộ top-3, score, cờ relevant, expected chunk và kết quả A/B; `report/strategy_comparison.json` lưu so sánh cùng contract giữa ba baseline.

**Điều hay nhất tôi học được từ thành viên khác / nhóm khác (qua demo):**
> HeadingChunker của Nguyễn Kim Quý cũng đạt 4/5 hit nhưng chỉ tạo 225 chunk,
> ít hơn khoảng 42% so với 386 chunk của Recursive; ở Q5, Heading đưa bằng chứng
> quyền riêng tư lên rank 1 còn Recursive ở rank 2–3. Tôi học được rằng lặp lại
> heading có thể tăng mật độ ngữ nghĩa và giảm chi phí lưu trữ khi tài liệu có
> cấu trúc tốt, dù Recursive vẫn tổng quát hơn khi đổi domain.

---

## Tự Đánh Giá (Phần Cá Nhân)

| Tiêu chí | Điểm tự đánh giá |
|----------|-------------------|
| Khởi động (Warm-up) | 5 / 5 |
| Hướng tiếp cận của tôi (My Approach) | 10 / 10 |
| Hoàn thiện code (Core Implementation — tests) | 30 / 30 |
| Dự đoán độ tương tự (Similarity Predictions) | 5 / 5 |
| Kết quả truy xuất của tôi (Competition Results) | 7 / 10 |
| **Tổng phần cá nhân** | **57 / 60** |
