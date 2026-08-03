# Báo Cáo Nhóm — Lab 7: Embedding & Vector Store

**Nhóm:** F2 — Lớp K4

**Thành viên:**
1. Nguyễn Kim Quý (2A202601456)
2. Nguyễn Vũ Việt Anh (2A202601742)
3. Nguyễn Minh Đạt (2A202601810)
4. Nguyễn Đăng Tuyên (2A202601622)
5. Nguyễn Văn Quân (2A202601544)

**Ngày:** 2026-08-03

> **Nộp 1 bản/nhóm.** Mỗi sinh viên vẫn nộp kết quả riêng trong
> `report/REPORT_CANHAN.md`. Bảng so sánh chính bên dưới chỉ dùng các lần chạy có
> cùng corpus, 5 query, metadata filter, top-3 và LocalEmbedder. Toàn bộ output
> máy đọc được lưu tại `report/benchmark_results.json` và
> `report/strategy_comparison.json` để có thể tái lập kết quả.

**Tổng điểm phần nhóm: 40** = Lựa chọn tài liệu (10) + Thiết kế chiến lược
(15) + Chất lượng truy xuất (10) + Thuyết trình (5).

---

## 1. Lựa chọn tài liệu (Document Set Quality) — Nhóm (10 điểm)

### Phạm vi bộ tài liệu

**Chủ đề K4:** Chính sách thương mại điện tử và hỗ trợ khách hàng.

> Nhóm xây dựng hệ thống RAG tra cứu chính sách mua bán trên Shopee, gồm trả
> hàng/hoàn tiền, đăng bán, sản phẩm cấm, thanh toán, vận chuyển và quyền riêng
> tư; chính sách bảo mật của Tiki được bổ sung để corpus có thêm nền tảng đối
> chiếu.

### Danh sách tài liệu

Số ký tự được tính từ phần thân sau khi `ingest.py` loại YAML front matter.

| # | Tên tài liệu | Nguồn | Ngày lấy / Phiên bản | Số ký tự | Metadata chính |
|---|---|---|---|---:|---|
| 1 | Chính sách trả hàng và hoàn tiền (Shopee) | [Shopee Help Center](https://help.shopee.vn/portal/4/article/77251) | 2026-08-03 / 2026-03-11 | 19.417 | `customer_role=both`, `category=returns` |
| 2 | Quy định về đăng bán sản phẩm trên Shopee | [Shopee Help Center](https://help.shopee.vn/portal/4/article/77246-QUY-%C4%90%E1%BB%8ANH-V%E1%BB%80-%C4%90%C4%82NG-B%C3%81N-S%E1%BA%A2N-PH%E1%BA%A8M-TR%C3%8AN-SHOPEE) | 2026-08-03 / 2024-08-21 | 21.315 | `customer_role=seller`, `category=listing` |
| 3 | Chính sách cấm và hạn chế sản phẩm (Shopee) | [Shopee Help Center](https://help.shopee.vn/portal/4/article/77247) | 2026-08-03 / 2025-05-05 | 12.665 | `customer_role=seller`, `category=listing` |
| 4 | Chính sách bảo mật (Shopee) | [Shopee Help Center](https://help.shopee.vn/portal/4/article/77244) | 2026-08-03 / 2026-06-11 | 42.942 | `customer_role=both`, `category=privacy` |
| 5 | Chính sách bảo mật thông tin cá nhân (Tiki) | [Tiki](https://tiki.vn/thong-tin/privacy-policy) | 2026-08-03 / 2022-11-11 | 9.272 | `customer_role=both`, `category=privacy` |
| 6 | Các phương thức thanh toán được hỗ trợ (Shopee) | [Shopee Help Center](https://help.shopee.vn/portal/4/article/79198) | 2026-08-03 / `not-stated` | 5.755 | `customer_role=buyer`, `category=payment` |
| 7 | Chính sách vận chuyển (Shopee) | [Shopee Help Center](https://help.shopee.vn/portal/4/article/77250) | 2026-08-03 / 2026-03-25 | 24.369 | `customer_role=both`, `category=shipping` |

Tổng corpus: **7 tài liệu, 135.735 ký tự**.

**Data governance:**

- [x] Chỉ dùng chính sách công khai từ Shopee/Tiki; không chứa thông tin đăng
  nhập, dữ liệu cá nhân hay tài liệu nội bộ.
- [x] Mỗi tài liệu có `source_url`, `retrieved_at`, `document_version`.
- [x] Mỗi tài liệu có trường bắt buộc `customer_role` và các trường hữu ích khác.

### Cấu trúc metadata

| Trường | Kiểu / ví dụ | Lợi ích cho retrieval |
|---|---|---|
| `doc_id` | `shopee-prohibited-products` | Truy vết chunk về đúng tài liệu gốc và hỗ trợ xóa theo tài liệu. |
| `title` | chuỗi | Hiển thị nguồn dễ hiểu trong top-k. |
| `platform` | `shopee`, `tiki` | Tránh trộn chính sách của hai sàn. |
| `customer_role` | `buyer`, `seller`, `both` | Lọc đúng đối tượng áp dụng theo yêu cầu K4. |
| `category` | `returns`, `listing`, `privacy`, `payment`, `shipping` | Thu hẹp tập ứng viên theo chủ đề. |
| `language` | `vi` | Chuẩn bị cho corpus đa ngôn ngữ. |
| `source_url`, `retrieved_at`, `document_version` | chuỗi | Kiểm chứng nguồn và phiên bản chính sách. |
| `chunk_index` | số nguyên | Do `ingest.py` gắn để debug ở mức chunk. |

---

## 2. Thiết kế chiến lược (Strategy Design) — Nhóm (15 điểm)

### Phân tích baseline

`ChunkingStrategyComparator().compare()` được chạy trên phần thân tài liệu,
không tính YAML front matter, với `chunk_size=500`.

| Tài liệu | Strategy | Số chunk | Độ dài TB | Nhận xét coherence |
|---|---|---:|---:|---|
| Trả hàng/hoàn tiền | FixedSize | 44 | 490,2 | Đều nhưng có thể cắt giữa điều khoản. |
| Trả hàng/hoàn tiền | Sentence | 42 | 459,6 | Giữ câu, đôi khi tách tiêu đề khỏi nội dung. |
| Trả hàng/hoàn tiền | Recursive | 60 | 321,7 | Ưu tiên đoạn/câu; chunk ngắn và tương đối mạch lạc. |
| Sản phẩm cấm | FixedSize | 29 | 485,0 | Có nguy cơ cắt giữa một mục liệt kê. |
| Sản phẩm cấm | Sentence | 55 | 227,9 | Nhiều chunk ngắn; danh sách không có dấu câu gây độ dài không đều. |
| Sản phẩm cấm | Recursive | 30 | 420,1 | Giữ được nhiều mục liền nhau dưới ngưỡng 500. |
| Phương thức thanh toán | FixedSize | 13 | 489,1 | Có thể trộn/cắt hai phương thức cạnh nhau. |
| Phương thức thanh toán | Sentence | 7 | 821,7 | Có chunk vượt 500 vì các dòng danh sách dài. |
| Phương thức thanh toán | Recursive | 16 | 357,1 | Tách tương đối tốt theo từng đoạn/phương thức. |

### Chiến lược của từng thành viên

Phần so sánh dưới đây chỉ ghi nhận các strategy có output tái lập trong
`report/strategy_comparison.json`: Nguyễn Kim Quý, Nguyễn Đăng Tuyên và hai
baseline dùng chung. Kết quả của thành viên khác chỉ được bổ sung sau khi chạy
đúng cùng corpus, 5 query, metadata filter và LocalEmbedder; không dùng số liệu
“gợi ý” hoặc kết quả từ corpus rút gọn.

**Thành viên 1 — Nguyễn Kim Quý: `HeadingChunker` (custom)**

- Nhận diện cả heading Markdown và tiêu đề điều/khoản như `A.`, `3.2.`, `4.5.`.
- Mục ngắn dưới 60 ký tự được gộp với mục sau.
- Mục dài trên 1.200 ký tự được recursive split và tiêu đề được gắn lại vào
  từng mảnh con để không mất ngữ cảnh.
- Mã nguồn: `src/custom_chunker.py`.

```python
chunker = HeadingChunker(min_chunk_chars=60, max_chunk_chars=1200)
```

**Thành viên 4 — Nguyễn Đăng Tuyên: `RecursiveChunker`**

- Dùng `chunk_size=500` và thứ tự separator mặc định
  `"\n\n" → "\n" → ". " → " " → hard split`.
- Phù hợp corpus chính sách có đoạn, điều khoản và danh sách; luôn bảo đảm mỗi
  chunk không vượt ngưỡng.

```python
chunker = RecursiveChunker(chunk_size=500)
```

### So sánh trên contract hiện tại

Tất cả hàng dưới đây dùng cùng 7 tài liệu, cùng 5 query, top-3 và
`sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2`. Hit chỉ được ghi
nhận khi chunk khớp cả `expected_doc_id` và `answer_marker`; đúng tài liệu nhưng
sai section vẫn là miss.

| Thành viên / baseline | Strategy | Chunk / độ dài TB | Hit top-3 | Query hit | Điểm mạnh | Điểm yếu |
|---|---|---:|---:|---|---|---|
| Baseline | Fixed 500/50 | 306 / 492,5 | 4/5 | Q1, Q3, Q4, Q5 | Kích thước ổn định, overlap giữ ranh giới | Q1/Q3 chỉ ở rank 2; có thể cắt giữa bằng chứng |
| Baseline | Sentence, 3 câu | 324 / 415,7 | 2/5 | Q1, Q4 | Giữ nguyên câu, hai hit ở rank 1 | Kích thước không đều; miss Q3/Q5 |
| Nguyễn Kim Quý | Heading 60/1200 | 225 / 611,3 | 4/5 | Q1, Q3, Q4, Q5 | Ít chunk nhất; Q1/Q4/Q5 ở rank 1 | Q3 ở rank 3; phụ thuộc cấu trúc heading |
| Nguyễn Đăng Tuyên | Recursive 500 | 386 / 349,3 | 4/5 | Q1, Q3, Q4, Q5 | Q1/Q3/Q4 ở rank 1; ranh giới tự nhiên | Nhiều chunk nhất; Q5 ở rank 2–3; không overlap |

**Kết luận:** LocalEmbedder giúp Fixed, Heading và Recursive cùng đạt 4/5, nhưng
không có strategy thắng tuyệt đối. Recursive có ranking tốt nhất ở Q3 và ba hit
rank 1; Heading đạt cùng số hit với ít hơn khoảng 42% chunk và đưa Q5 lên rank 1;
Fixed cho thấy overlap nhỏ vẫn cạnh tranh. Sentence yếu hơn vì các câu/list dài
làm kích thước chunk thiếu ổn định. Q2 là failure chung cần hybrid lexical
reranking hoặc query expansion, không chỉ đổi ranh giới chunk.

---

## 3. Câu hỏi đánh giá & chất lượng truy xuất — Nhóm (10 điểm)

### Năm query và gold answer đã chốt

Không thay đổi các query sau khi bắt đầu so sánh strategy.

| # | Loại | Query | Gold answer | Bằng chứng kỳ vọng |
|---|---|---|---|---|
| 1 | Số liệu + ngoại lệ | Người mua có bao nhiêu ngày để yêu cầu trả hàng/hoàn tiền kể từ khi giao hàng thành công? | 15 ngày; riêng thực phẩm tươi sống và đông lạnh là 24 giờ. | `shopee-returns-refunds`, marker `15 (mười lăm) ngày` |
| 2 | Liệt kê + filter | Shopee cấm người bán đăng bán những loại vũ khí nào? | Súng; kiếm/mác/lê/dao găm/cung nỏ; hơi cay; dùi cui; tay đấm; phụ kiện súng; dao thuộc phạm vi chính sách. | `shopee-prohibited-products`, mục 4.5; `customer_role=seller` |
| 3 | Quy trình/thời hạn | Nếu hàng bị hư hại trong quá trình chuyển hoàn thành công, người bán có bao nhiêu ngày để khiếu nại? | 03 ngày; trường hợp thất lạc là 07 ngày. | `shopee-shipping`, marker `trong vòng 03 ngày` |
| 4 | Điều kiện/giới hạn | Giới hạn giá trị đơn hàng khi thanh toán bằng Google Pay trên Shopee là bao nhiêu? | 10.000–120.000.000 VNĐ. | `shopee-payment-methods`, mục 8 |
| 5 | Địa chỉ/quy trình | Người dùng có thể gửi khiếu nại hoặc yêu cầu về quyền riêng tư dữ liệu cá nhân tới đâu trên Shopee? | Email `dpo.vn@shopee.com` hoặc liên kết trong chính sách. | `shopee-privacy`, mục quyền người dùng |

File máy đọc: `data/k4_ecommerce/benchmark_queries.json`.

### Tổng hợp lần chạy chung hiện tại

| # | Strategy có bằng chứng trong top-3 | Đánh giá |
|---|---|---|
| 1 | Fixed rank 2; Sentence, Heading, Recursive rank 1 | Cả bốn strategy lấy được mốc 15 ngày và ngoại lệ 24 giờ. |
| 2 | Không có | Filter giảm nhiễu sai vai trò nhưng chưa đưa mục 4.5 vào top-3. |
| 3 | Fixed rank 2; Heading rank 3; Recursive rank 1 | Recursive giữ trọn hai mốc 03/07 ngày và xếp đúng bằng chứng cao nhất. |
| 4 | Cả bốn strategy rank 1 | LocalEmbedder phân biệt đúng mục Google Pay và hạn mức tương ứng. |
| 5 | Fixed/Heading rank 1; Recursive rank 2–3 | Metadata filter đúng platform/category; Sentence vẫn miss. |

### A/B metadata filter — Query 2

Với strategy Recursive của Tuyên:

| Nhánh | Số ứng viên | Top-3 | Có marker mục vũ khí? |
|---|---:|---|---|
| Không filter | 386 | `prohibited-products::0`, `shipping::4`, `prohibited-products::27` | Không |
| `customer_role=seller` | 82 | `prohibited-products::0`, `prohibited-products::27`, `listing-rules::48` | Không |

Filter làm top-3 đổi hoàn toàn và loại nhiễu buyer/both, nhưng chưa lấy đúng
section vũ khí. Kết luận: metadata cải thiện phạm vi ứng viên, không thay thế
ranking semantic ở mức chunk. Với câu 3, nhóm cố ý không lọc `buyer`, vì tài
liệu vận chuyển đúng có `customer_role=both`; equality filter quá chặt sẽ làm
mất recall.

---

## 4. Demo và bài học nhóm — Nhóm (5 điểm)

**Insights chính để trình bày:**

1. Phải chấm nội dung chunk, không chỉ `doc_id`: đúng tài liệu nhưng sai section
   không cung cấp bằng chứng cho agent.
2. Strategy theo heading chỉ hiệu quả nếu crawler bảo toàn hoặc chunker nhận diện
   được cấu trúc điều/khoản. Regex chỉ nhận `#` ban đầu tạo đúng 7 chunk khổng lồ;
   bản sửa nhận thêm `A.`, `3.2.`, `4.5.` và giảm còn 225 chunk.
3. Metadata filter giảm nhiễu theo vai trò nhưng equality strict có thể loại nhầm
   tài liệu `customer_role=both`.
4. Score cosine cao chỉ là tín hiệu xếp hạng; ví dụ Q2 có top-1 score 0,6197 và
   đúng tài liệu nhưng không chứa danh sách vũ khí, nên vẫn là miss.

**Nếu làm lại:** nhóm sẽ batch/cache embedding, thử overlap nhỏ cho Recursive và
hybrid lexical reranking cho các query liệt kê thực thể hoặc có số liệu/tên riêng.

### Failure case có bằng chứng

Query 2 hỏi những loại vũ khí bị cấm. Sau filter, Recursive trả top-1
`shopee-prohibited-products::chunk_0` (score 0,6197), nhưng chunk này chỉ nói về
đối tượng và phạm vi áp dụng. Bằng chứng nằm ở chunk 7, mục 4.5. Đây là trường
hợp đúng domain, đúng `doc_id` nhưng sai section: embedding ưu tiên các từ chung
“Shopee”, “người bán”, “chính sách cấm” hơn danh sách thực thể cụ thể. Cả bốn
strategy đều miss Q2. Hướng cải thiện là gắn heading mục vào từng mảnh, query
expansion (`súng`, `dao`, `cung nỏ`) và hybrid lexical reranking.

---

## Tự đánh giá phần nhóm

| Tiêu chí | Điểm tự đánh giá hiện tại |
|---|---:|
| Lựa chọn tài liệu | 9/10 |
| Thiết kế chiến lược | 14/15 |
| Chất lượng truy xuất | 7/10 — 4/5 hit, ba câu của Recursive ở rank 1 |
| Thuyết trình | 5/5 |
| **Tổng** | **35/40** |
