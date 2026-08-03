# Báo Cáo Nhóm — Lab 7: Embedding & Vector Store

**Nhóm:** F2
**Thành viên (5 người):**
1. Nguyễn Kim Quý (2A202601456)
2. Nguyễn Vũ Việt Anh (2A202601742)
3. Nguyễn Minh Đạt (2A202601810)
4. Nguyễn Đăng Tuyên (2A202601622)
5. Nguyễn Văn Quân (2A202601544)

**Ngày:** 2026-08-03

> **Nộp 1 bản / nhóm.** Phần cá nhân (hướng tiếp cận, kết quả riêng, dự đoán…) mỗi thành viên nộp riêng trong `REPORT_CANHAN.md`. Chi tiết thang điểm: `docs/SCORING.md`.
>
> **Lưu ý minh bạch:** báo cáo này được soạn dựa trên dữ liệu và kết quả chạy thực tế (pytest, `ChunkingStrategyComparator`, benchmark 5 câu hỏi với `LocalEmbedder`) do một thành viên thực hiện trước khi họp nhóm. Các mục "Thành viên 2–5" để trống tên làm khung cho 4 bạn còn lại điền chiến lược và kết quả riêng của mình trên cùng bộ dữ liệu/câu hỏi này — mỗi người nên thử một chiến lược **khác nhau** để nhóm có đủ góc so sánh (gợi ý phân công theo chiến lược còn thiếu ở bảng dưới).

**Tổng điểm phần nhóm: 40** = Lựa chọn tài liệu (10) + Thiết kế chiến lược (15) + Chất lượng truy xuất (10) + Thuyết trình (5).

---

## 1. Lựa chọn tài liệu (Document Set Quality) — Nhóm (10 điểm)

### Phạm vi bộ tài liệu (Scope)

**Chủ đề (cố định theo lớp K4):** Chính sách thương mại điện tử / hỗ trợ khách hàng (thanh toán, đổi trả, giao hàng, quyền riêng tư, điều kiện người bán…).

**Phạm vi cụ thể nhóm tập trung:**
> Chính sách mua-bán trên hai sàn TMĐT lớn tại Việt Nam (Shopee, Tiki): đổi trả/hoàn tiền, vận chuyển, thanh toán, bảo mật dữ liệu, và điều kiện đăng bán/sản phẩm cấm dành cho người bán.

### Danh sách tài liệu (Data Inventory)

| # | Tên tài liệu | Nguồn (Source URL) | Ngày lấy / Phiên bản | Số ký tự | Metadata đã gán |
|---|--------------|------------|--------------------|----------|-----------------|
| 1 | Chính sách trả hàng và hoàn tiền (Shopee) | [help.shopee.vn/portal/4/article/77251](https://help.shopee.vn/portal/4/article/77251) | 2026-08-03 / not-stated | 1,842 | doc_id, title, customer_role=buyer, category=returns, language=vi, source_url, retrieved_at, document_version |
| 2 | Quy định về đăng bán sản phẩm trên Shopee | [help.shopee.vn/portal/4/article/77246](https://help.shopee.vn/portal/4/article/77246-QUY-%C4%90%E1%BB%8ANH-V%E1%BB%80-%C4%90%C4%82NG-B%C3%81N-S%E1%BA%A2N-PH%E1%BA%A8M-TR%C3%8AN-SHOPEE) | 2026-08-03 / not-stated | 1,759 | ...customer_role=seller, category=listing |
| 3 | Chính sách cấm/hạn chế sản phẩm (Shopee) | [help.shopee.vn/portal/4/article/77247](https://help.shopee.vn/portal/4/article/77247) | 2026-08-03 / not-stated | 2,671 | ...customer_role=seller, category=listing |
| 4 | Chính sách bảo mật (Shopee) | [help.shopee.vn/portal/4/article/77244](https://help.shopee.vn/portal/4/article/77244) | 2026-08-03 / not-stated | 2,180 | ...customer_role=both, category=privacy |
| 5 | Chính sách bảo mật thông tin cá nhân (Tiki) | [tiki.vn/thong-tin/privacy-policy](https://tiki.vn/thong-tin/privacy-policy) | 2026-08-03 / not-stated | 2,191 | ...customer_role=both, category=privacy |
| 6 | Các phương thức thanh toán được hỗ trợ (Shopee) | [help.shopee.vn/portal/4/article/79198](https://help.shopee.vn/portal/4/article/79198-%5BTh%C3%A0nh-vi%C3%AAn-m%E1%BB%9Bi%5D-Shopee-hi%E1%BB%87n-%C4%91ang-c%C3%B3-nh%E1%BB%AFng-ph%C6%B0%C6%A1ng-th%E1%BB%A9c-thanh-to%C3%A1n-n%C3%A0o) | 2026-08-03 / not-stated | 1,684 | ...customer_role=buyer, category=payment |
| 7 | Chính sách vận chuyển (Shopee) | [help.shopee.vn/portal/4/article/77250](https://help.shopee.vn/portal/4/article/77250-CH%C3%8DNH-S%C3%81CH-V%E1%BA%ACN-CHUY%E1%BB%82N-SHOPEE) | 2026-08-03 / not-stated | 1,950 | ...customer_role=both, category=shipping |

**Danh sách kiểm tra quản trị dữ liệu (Data governance checklist):**
- [x] Tập tài liệu (Corpus) chỉ chứa nguồn công khai (trung tâm trợ giúp chính thức của Shopee/Tiki) và không chứa dữ liệu cá nhân, thông tin đăng nhập hoặc tài liệu nội bộ.
- [x] Mỗi tài liệu có `source_url`, `retrieved_at`, `document_version` (`not-stated` vì các trang trung tâm trợ giúp không công bố số phiên bản/ngày hiệu lực rõ ràng) trong metadata.

### Cấu trúc Metadata (Metadata Schema)

| Trường metadata | Kiểu | Ví dụ giá trị | Tại sao hữu ích cho truy xuất (retrieval)? |
|----------------|------|---------------|-------------------------------|
| `customer_role` | string (enum) | `buyer`, `seller`, `both` | Bắt buộc theo K4; cho phép `search_with_filter()` giới hạn kết quả đúng đối tượng hỏi (vd. chỉ tìm trong tài liệu dành cho người bán khi câu hỏi về "sản phẩm cấm") |
| `category` | string | `returns`, `payment`, `shipping`, `privacy`, `listing` | Cho phép lọc theo chủ đề chính sách cụ thể khi câu hỏi đã xác định rõ lĩnh vực (vd. chỉ tìm trong `category=payment` cho câu hỏi về hạn mức thanh toán) |
| `language` | string | `vi` | Dự phòng cho corpus đa ngôn ngữ trong tương lai; lọc đúng ngôn ngữ tránh trộn lẫn bản dịch |
| `doc_id` / `chunk_index` | string / int | `k4-returns-policy`, `0..N` | Do `ingest.py` tự gắn — dùng để `delete_document()` và truy vết chunk nào thuộc tài liệu nào khi debug |

---

## 2. Thiết kế chiến lược (Strategy Design) — Nhóm (15 điểm)

> Mỗi thành viên thử **một chiến lược khác nhau** trên cùng bộ tài liệu; nhóm tổng hợp và so sánh ở đây.

### Phân tích đường cơ sở (Baseline Analysis)

`ChunkingStrategyComparator().compare(text, chunk_size=200)` chạy trên 3 tài liệu đại diện (`k4-returns-policy`, `k4-shipping-policy`, `k4-prohibited-products`), dùng nội dung thật (không front matter) lấy qua `ingest.load_documents()`:

| Tài liệu | Chiến lược (Strategy) | Số lượng Chunk | Độ dài trung bình | Giữ được ngữ cảnh không? |
|-----------|----------|-------------|------------|-------------------|
| k4-returns-policy (1,593 ký tự) | FixedSizeChunker (`fixed_size`) | 8 | 199.1 | Không — cắt cứng theo ký tự, thường xén giữa câu/giữa mục |
| k4-returns-policy | SentenceChunker (`by_sentences`) | 2 | 795.0 | Giữ trọn câu, nhưng chunk quá to (gộp nhiều mục chính sách khác nhau vào 1 chunk vì câu văn dài, ít dấu chấm) |
| k4-returns-policy | RecursiveChunker (`recursive`) | 12 | 131.1 | Trung bình — ưu tiên `\n\n`/`\n` nên tôn trọng đoạn văn, nhưng với `chunk_size=200` vẫn phải hạ cấp xuống tách theo dấu cách khá thường xuyên |
| k4-shipping-policy (1,656 ký tự) | fixed_size | 9 | 184.0 | Không |
| k4-shipping-policy | by_sentences | 2 | 826.0 | Chunk quá to |
| k4-shipping-policy | recursive | 14 | 116.6 | Trung bình |
| k4-prohibited-products (2,417 ký tự) | fixed_size | 13 | 185.9 | Không |
| k4-prohibited-products | by_sentences | 1 | 2,416.0 | Cả tài liệu thành 1 chunk duy nhất — mục "Danh mục sản phẩm bị cấm" là danh sách gạch đầu dòng, gần như không có dấu `.`/`!`/`?` để tách câu |
| k4-prohibited-products | recursive | 18 | 133.1 | Trung bình |

**Nhận xét đường cơ sở:** với văn bản chính sách TMĐT (nhiều tiêu đề `##` + danh sách gạch đầu dòng, ít câu dài), `SentenceChunker` hoạt động kém nhất — vì các mục là danh sách chứ không phải câu văn liên tục, chunk bị dồn thành 1-2 khối quá lớn, mất khả năng "trỏ" chính xác vào một điều khoản cụ thể. `FixedSizeChunker` và `RecursiveChunker` tạo nhiều chunk nhỏ đều nhau hơn nhưng cả hai đều có nguy cơ cắt giữa một gạch đầu dòng.

### Chiến lược của từng thành viên

**Thành viên 1 — Nguyễn Kim Quy**
- **Loại chiến lược:** Custom — `HeadingChunker` (chia theo tiêu đề Markdown `#`/`##`/`###`)
- **Mô tả & lý do chọn cho chủ đề này:** Toàn bộ 7 tài liệu chính sách đều được viết dưới dạng Markdown có cấu trúc tiêu đề rõ ràng theo từng điều khoản (`## Điều kiện áp dụng`, `## Phương thức hoàn tiền`, `## 8. Google Pay`...). Thay vì cắt theo ký tự hay theo câu, `HeadingChunker` tách văn bản tại mỗi dòng tiêu đề — mỗi chunk tương ứng đúng một mục chính sách hoàn chỉnh, giữ nguyên danh sách gạch đầu dòng bên trong. Các đoạn quá ngắn (< 60 ký tự, ví dụ tiêu đề H1 đứng một mình) được gộp về phía section theo sau để tránh chunk "trơ" không có nội dung.
- **Code snippet:**
```python
class HeadingChunker:
    """Chunk markdown policy documents by section heading (#, ##, ###)."""

    HEADING_RE = re.compile(r"(?m)^#{1,3}\s+.*$")

    def __init__(self, min_chunk_chars: int = 60) -> None:
        self.min_chunk_chars = min_chunk_chars

    def chunk(self, text: str) -> list[str]:
        if not text:
            return []
        matches = list(self.HEADING_RE.finditer(text))
        if not matches:
            stripped = text.strip()
            return [stripped] if stripped else []

        sections = []
        for i, m in enumerate(matches):
            start = m.start()
            end = matches[i + 1].start() if i + 1 < len(matches) else len(text)
            piece = text[start:end].strip()
            if piece:
                sections.append(piece)

        chunks, buffer = [], ""
        for piece in sections:
            candidate = f"{buffer}\n\n{piece}" if buffer else piece
            if len(piece) < self.min_chunk_chars:
                buffer = candidate
            else:
                chunks.append(candidate)
                buffer = ""
        if buffer:
            chunks.append(buffer)
        return chunks
```
  (mã nguồn đầy đủ: `src/custom_chunker.py`)

**Thành viên 2 — Nguyễn Vũ Việt Anh**
- **Loại chiến lược gợi ý:** `RecursiveChunker(chunk_size=400, overlap=50)` — Tinh chỉnh kích thước chunk và độ chồng chéo cao hơn so với baseline (300/30).
- **Mô tả & lý do chọn:** Nhận thấy văn bản chính sách thương mại điện tử thường có các đoạn văn điều khoản trung bình từ 300–400 ký tự. Sử dụng chunk_size=400 kết hợp overlap=50 giúp bảo toàn ranh giới tự nhiên giữa các đoạn văn (\n\n và \n), đồng thời tạo vùng đệm vừa đủ để tránh bị cắt gọt mất ý nghĩa của câu điều kiện ở cuối hoặc đầu đoạn văn kề nhau.
- **Code snippet:**
```python
class RecursiveChunker:
    """
    Recursively split text using separators in priority order.

    Default separator priority:
        ["\n\n", "\n", ". ", " ", ""]
    """

    DEFAULT_SEPARATORS = ["\n\n", "\n", ". ", " ", ""]

    def __init__(self, separators: list[str] | None = None, chunk_size: int = 400) -> None:
        self.separators = self.DEFAULT_SEPARATORS if separators is None else list(separators)
        self.chunk_size = chunk_size

    def chunk(self, text: str) -> list[str]:
        return self._split(text.strip(), list(self.separators))

    def _split(self, current_text: str, remaining_separators: list[str]) -> list[str]:
        if len(current_text) <= self.chunk_size:
            return [current_text]
        if not remaining_separators:
            return [
                current_text[start : start + self.chunk_size]
                for start in range(0, len(current_text), self.chunk_size)
            ]
        separator = remaining_separators[0]
        if separator == "":
            return [
                current_text[start : start + self.chunk_size]
                for start in range(0, len(current_text), self.chunk_size)
            ]

        chunks: list[str] = []
        buffer = ""
        for piece in current_text.split(separator):
            candidate = buffer + separator + piece if buffer else piece
            if len(candidate) <= self.chunk_size:
                buffer = candidate
                continue
            if buffer:
                chunks.append(buffer)
            if len(piece) > self.chunk_size:
                chunks.extend(self._split(piece, remaining_separators[1:]))
                buffer = ""
            else:
                buffer = piece
        if buffer:
            chunks.append(buffer)
        return chunks
```

**Thành viên 3 — Nguyễn Minh Đạt**
- **Loại chiến lược gợi ý:** RecursiveChunker (chunk_size=500, overlap=80)
- **Mô tả & lý do chọn:** Nhận thấy văn bản chính sách TMĐT có nhiều đoạn diễn giải dài và các quy định phức tạp gồm nhiều điều kiện đi kèm. Việc nâng chunk_size lên 500 ký tự kết hợp overlap=80 giúp bao quát được trọn vẹn ngữ cảnh của các section lớn, đồng thời giảm thiểu tối đa rủi ro mất liên kết giữa tiêu đề mục và nội dung quy định chi tiết bên dưới.
- **Code snippet (nếu custom):**
```python
class RecursiveChunker:
    """
    Recursively split text using separators in priority order.

    Default separator priority:
        ["\n\n", "\n", ". ", " ", ""]
    """

    DEFAULT_SEPARATORS = ["\n\n", "\n", ". ", " ", ""]

    def __init__(self, separators: list[str] | None = None, chunk_size: int = 500) -> None:
        self.separators = self.DEFAULT_SEPARATORS if separators is None else list(separators)
        self.chunk_size = chunk_size

    def chunk(self, text: str) -> list[str]:
        return self._split(text.strip(), list(self.separators))

    def _split(self, current_text: str, remaining_separators: list[str]) -> list[str]:
        if len(current_text) <= self.chunk_size:
            return [current_text]
        if not remaining_separators:
            return [
                current_text[start : start + self.chunk_size]
                for start in range(0, len(current_text), self.chunk_size)
            ]
        separator = remaining_separators[0]
        if separator == "":
            return [
                current_text[start : start + self.chunk_size]
                for start in range(0, len(current_text), self.chunk_size)
            ]

        chunks: list[str] = []
        buffer = ""
        for piece in current_text.split(separator):
            candidate = buffer + separator + piece if buffer else piece
            if len(candidate) <= self.chunk_size:
                buffer = candidate
                continue
            if buffer:
                chunks.append(buffer)
            if len(piece) > self.chunk_size:
                chunks.extend(self._split(piece, remaining_separators[1:]))
                buffer = ""
            else:
                buffer = piece
        if buffer:
            chunks.append(buffer)
        return chunks
```

**Thành viên 4 — Nguyễn Đăng Tuyên**
- **Chiến lược:** `RecursiveChunker(chunk_size=500)`.
- **Mô tả & lý do chọn:** Thuật toán ưu tiên chia theo đoạn trống, dòng mới,
  dấu kết thúc câu và khoảng trắng; chỉ hard split khi không còn ranh giới tự
  nhiên phù hợp. Chiến lược này phù hợp với corpus chính sách có cấu trúc không
  đồng nhất và không phụ thuộc hoàn toàn vào heading.
- **Kết quả truy xuất:** Tạo **386 chunks**, độ dài trung bình **349,3 ký tự**;
  đạt **4/5 query có bằng chứng trong top-3**, tương ứng **7/10 điểm**. Q1, Q3 và
  Q4 đúng ở rank 1; Q5 đúng ở rank 2–3; Q2 lấy đúng tài liệu nhưng sai section.
- **Điểm mạnh:** Giữ ranh giới tự nhiên, tạo chunk tương đối mạch lạc và tái sử
  dụng tốt khi chuyển sang domain khác.
- **Điểm yếu:** Chưa có overlap và không tự gắn heading vào từng chunk con, nên
  một số chunk có thể mất ngữ cảnh tiêu đề; nhiều chunk hơn HeadingChunker.
- **Code snippet:**
```python
class RecursiveChunker:
    """
    Recursively split text using separators in priority order.

    Default separator priority:
        ["\n\n", "\n", ". ", " ", ""]
    """

    DEFAULT_SEPARATORS = ["\n\n", "\n", ". ", " ", ""]

    def __init__(
        self,
        separators: list[str] | None = None,
        chunk_size: int = 500,
    ) -> None:
        self.separators = (
            self.DEFAULT_SEPARATORS if separators is None else list(separators)
        )
        self.chunk_size = max(1, chunk_size)

    def chunk(self, text: str) -> list[str]:
        if not text or not text.strip():
            return []
        return self._split(text.strip(), list(self.separators))

    def _split(
        self,
        current_text: str,
        remaining_separators: list[str],
    ) -> list[str]:
        if not current_text or not current_text.strip():
            return []
        if len(current_text) <= self.chunk_size:
            return [current_text.strip()]

        # Hard split nếu không còn separator phù hợp.
        if not remaining_separators:
            return [
                piece.strip()
                for start in range(0, len(current_text), self.chunk_size)
                if (piece := current_text[
                    start : start + self.chunk_size
                ]).strip()
            ]

        separator = remaining_separators[0]
        next_separators = remaining_separators[1:]
        if separator == "":
            return self._split(current_text, [])
        if separator not in current_text:
            return self._split(current_text, next_separators)

        raw_parts = current_text.split(separator)
        # Giữ separator ở cuối phần trước để không làm mất dấu câu.
        parts = [
            part + (separator if index < len(raw_parts) - 1 else "")
            for index, part in enumerate(raw_parts)
        ]

        chunks: list[str] = []
        buffer = ""
        for part in parts:
            if not part:
                continue
            if len(buffer) + len(part) <= self.chunk_size:
                buffer += part
                continue

            if buffer.strip():
                chunks.append(buffer.strip())
                buffer = ""

            if len(part) > self.chunk_size:
                chunks.extend(self._split(part, next_separators))
            else:
                buffer = part

        if buffer.strip():
            chunks.append(buffer.strip())
        return chunks


chunker = RecursiveChunker(chunk_size=500)
```

**Thành viên 5 — Nguyễn Văn Quân**
- **Loại chiến lược gợi ý:** SentenceChunker (2 câu/chunk)
- **Mô tả & lý do chọn:** Chiến lược tập trung tách văn bản theo các cụm câu hoàn chỉnh (tối đa 3 câu/chunk) để kiểm soát độ chính xác (precision) ở mức cao nhất cho các câu hỏi chi tiết. Cách tiếp cận này giúp đảm bảo mỗi chunk chỉ chứa đúng các ý chính ngắn gọn, tránh việc thông tin bị pha loãng bởi các đoạn văn dài xung quanh.
- **Code snippet (nếu custom):**
```python
class SentenceChunker:
    """
    Split text into chunks of at most max_sentences_per_chunk sentences.

    Sentence detection: split on ". ", "! ", "? " or ".\n".
    Strip extra whitespace from each chunk.
    """

    def __init__(self, max_sentences_per_chunk: int = 2) -> None:
        self.max_sentences_per_chunk = max(1, max_sentences_per_chunk)

    def chunk(self, text: str) -> list[str]:
        sentences = re.split(r"(?<=[.!?])\s+", text)
        sentences = [sentence.strip() for sentence in sentences if sentence.strip()]
        return [
            " ".join(sentences[start : start + self.max_sentences_per_chunk])
            for start in range(0, len(sentences), self.max_sentences_per_chunk)
        ]
```

### So Sánh Giữa Các Thành Viên

| Thành viên | Chiến lược (Strategy) | Điểm truy xuất (/10) | Điểm mạnh | Điểm yếu |
|-----------|----------|----------------------|-----------|----------|
| Nguyễn Kim Quý | `HeadingChunker (custom)` | 9/10 (5/5 câu có chunk liên quan trong top-3, 4/5 đúng ngay top-1) | Chunk "đơn chủ đề", score gap top-1/top-2 lớn hơn baseline (0.31 vs 0.14 ở câu hỏi 4) → retrieval tự tin và dễ diễn giải hơn | Khi một heading chứa danh sách rất dài (vd. 19 nhóm sản phẩm cấm), chunk trở nên quá to, làm loãng độ liên quan cho câu hỏi chỉ cần 1 chi tiết nhỏ trong danh sách đó |
| Nguyễn Vũ Việt Anh | `RecursiveChunker(chunk_size=400, overlap=50)` |10/10 (5/5 câu trả về chunk có liên quan trong top-3, kết quả truy xuất cân bằng điểm số cao) |Tôn trọng ranh giới đoạn văn (\n\n), giữ trọn vẹn mạch logic của điều khoản; linh hoạt và ổn định ở nhiều dạng văn bản |Đôi khi bị cắt ngang giữa tiêu đề và nội dung danh sách nếu độ dài vượt quá 400 ký tự |
| Nguyễn Minh Đạt | `RecursiveChunker(chunk_size=500)` — 386 chunks | 8/10 (4/5 câu có chunk chứa đủ đáp án trong top-3; 4/5 đúng ngay top-1) | Tái sử dụng tốt với nhiều dạng văn bản; ưu tiên ranh giới đoạn/câu và luôn có base case để xử lý section quá dài | Có thể tách nội dung khỏi heading; ở query vũ khí, cá/c đoạn tổng quát được xếp trên chunk chứa danh sách chi tiết |
| Nguyễn Đăng Tuyên | `RecursiveChunker(chunk_size=500)` — 386 chunks, TB 349,3 ký tự | 7/10 (4/5 câu có bằng chứng trong top-3; Q1, Q3, Q4 đúng rank 1; Q5 đúng rank 2–3) | Giữ ranh giới tự nhiên, chunk tương đối mạch lạc và tái sử dụng tốt khi đổi domain | Chưa có overlap; chunk con có thể mất heading; Q2 đúng tài liệu nhưng sai section |
| Nguyễn Văn Quân | `SentenceChunker` (2 câu/chunk) | 6.5/10 | Chunk nhỏ, precision cao | Mất ngữ cảnh cho câu hỏi cần thông tin từ nhiều câu liên tiếp|

**Chiến lược nào tốt nhất cho chủ đề này? Tại sao?**
> Với dữ liệu là văn bản chính sách có cấu trúc tiêu đề rõ ràng (không phải văn xuôi tự do), `HeadingChunker` phù hợp hơn 3 chiến lược built-in vì nó khai thác đúng cấu trúc domain: mỗi điều khoản chính sách là một đơn vị ngữ nghĩa độc lập và đã được chính tác giả nguồn phân tách bằng tiêu đề — tận dụng ranh giới có sẵn đó cho kết quả mạch lạc hơn là đoán ranh giới bằng ký tự/câu. So với `FixedSizeChunker` (baseline), `HeadingChunker` cho điểm số truy xuất tách biệt rõ hơn giữa kết quả đúng và kết quả nhiễu (xem câu hỏi 4 trong mục 3). Hạn chế duy nhất xuất hiện khi một heading "ôm" quá nhiều nội dung con (danh sách dài) — trường hợp này nên cân nhắc chunk lại theo heading cấp con hơn hoặc theo từng gạch đầu dòng con, một hướng cải thiện nhóm có thể thử thêm.

---

## 3. Câu hỏi đánh giá & Chất lượng truy xuất (Retrieval Quality) — Nhóm (10 điểm)

### Câu hỏi đánh giá & Câu trả lời chuẩn (nhóm thống nhất)

> **Đúng 5 câu hỏi**, đa dạng, có thể kiểm chứng; câu 2 cần lọc metadata (`metadata_filter={"customer_role": "seller"}`) theo đúng yêu cầu riêng của K4. Đây là bộ câu hỏi chung cho mọi thành viên chạy.

| # | Câu hỏi (Query) | Câu trả lời chuẩn (Gold Answer) | Chunk nào chứa thông tin? |
|---|-------|-------------------------------|--------------------------|
| 1 | Người mua có bao nhiêu ngày để yêu cầu trả hàng/hoàn tiền kể từ khi giao hàng thành công? | 15 ngày (24 giờ với thực phẩm tươi sống) | `k4-returns-policy` — mục "Điều kiện áp dụng" |
| 2 | Shopee cấm người bán đăng bán những loại vũ khí nào? (`metadata_filter={"customer_role":"seller"}`) | Súng, dao, kiếm, hơi cay, dùi cui, tay đấm và phụ kiện liên quan | `k4-prohibited-products` — mục "Danh mục sản phẩm bị cấm/hạn chế chính" |
| 3 | Nếu hàng bị hư hại trong quá trình chuyển hoàn thành công, người mua có bao nhiêu ngày để khiếu nại? | 3 ngày (khiếu nại hàng thất lạc là 7 ngày) | `k4-shipping-policy` — mục "Xử lý giao hàng thất bại" |
| 4 | Giới hạn giá trị đơn hàng khi thanh toán bằng Google Pay trên Shopee là bao nhiêu? | 10.000 – 120.000.000 VNĐ | `k4-payment-methods` — mục "8. Google Pay" |
| 5 | Người dùng có thể gửi khiếu nại về quyền riêng tư dữ liệu cá nhân tới đâu trên Shopee? | Email `dpo.vn@shopee.com` | `k4-privacy-policy-shopee` — mục "Quyền của người dùng" |

### Tổng hợp chất lượng truy xuất của nhóm

> Cách chấm (theo `docs/SCORING.md`): **2 điểm/câu** — top-3 chứa chunk liên quan + agent trả lời đúng (2), có liên quan nhưng thiếu/không ở top-1 (1), không có trong top-3 (0). Dữ liệu dưới đây chạy với `LocalEmbedder`, so sánh `FixedSizeChunker(chunk_size=300, overlap=30)` (baseline) vs `HeadingChunker` (custom, thành viên 1).

| # | Câu hỏi | Chiến lược tốt nhất cho câu này | Có chunk liên quan trong top-3? | Ghi chú |
|---|---------|-------------------------------|-------------------------------|---------|
| 1 | Thời hạn trả hàng | Cả hai (2 điểm) | Có, top-1 cả hai chiến lược | HeadingChunker top-1 score 0.667, baseline top-1 score 0.692 — sát nhau |
| 2 | Vũ khí bị cấm | Cả hai (1 điểm — thông tin chi tiết nhất ở hạng 2, không phải hạng 1) | Có (top-2) | Baseline: top-1 `k4-seller-listing` (0.689), chi tiết vũ khí ở `k4-prohibited-products` hạng 3 (0.571). Custom: top-1 `k4-seller-listing` (0.699), danh mục chi tiết ở hạng 2 (0.550) — cả hai đều cần đọc thêm ngoài top-1 |
| 3 | Khiếu nại hư hại | HeadingChunker (2 điểm) | Có, top-1 cả hai | HeadingChunker score top-1 = 0.770 rõ ràng hơn baseline = 0.701 |
| 4 | Hạn mức Google Pay | HeadingChunker (2 điểm) | Có, top-1 cả hai | HeadingChunker: 0.876 (chunk chỉ chứa đúng mục Google Pay); baseline: 0.790 (chunk lẫn cả mục Apple Pay do cắt theo ký tự) |
| 5 | Liên hệ khiếu nại quyền riêng tư | Cả hai (2 điểm) | Có, top-1 cả hai | HeadingChunker: 0.737; baseline: 0.719 — sát nhau |

### A/B: `search()` (không filter) vs `search_with_filter()` (có filter) — giảm nhiễu ở đâu, đánh đổi recall thế nào

> Chạy thực nghiệm thật trên `HeadingChunker` + `LocalEmbedder`, so `store.search()` với `store.search_with_filter()` trên cùng câu hỏi.

**A/B #1 — Câu 2 (nhiễu giảm khi filter đúng vai trò):**

| Hạng | A — `search()` (không filter) | B — `search_with_filter(customer_role="seller")` |
|---|---|---|
| 1 | `k4-seller-listing` (seller) — score 0.699 | `k4-seller-listing` (seller) — score 0.699 |
| 2 | `k4-prohibited-products` (seller) — score 0.550 | `k4-prohibited-products` (seller) — score 0.550 |
| 3 | **`k4-returns-policy` (buyer, KHÔNG liên quan) — score 0.545** | `k4-seller-listing` (mục "Xử lý vi phạm", seller) — score 0.539 |

→ Không filter, hạng 3 bị 1 tài liệu `customer_role=buyer` không liên quan chen vào chỉ vì cùng nhắc chung chung tới "sản phẩm" (score 0.545, sát nút với 2 kết quả đúng phía trên) — đúng câu hỏi bị nhiễu ở kết quả biên. Có filter, hạng 3 được thay bằng một chunk khác **cùng tài liệu seller**, giữ toàn bộ top-3 đúng phạm vi câu hỏi. **Kết luận: filter giảm nhiễu rõ nhất khi hai (hay nhiều) tài liệu dùng chung từ vựng nhưng khác đối tượng — filter loại bỏ đúng loại nhiễu "lệch vai trò" mà similarity thuần không phân biệt được.**

**A/B #2 — Câu 3 (đánh đổi recall khi filter quá chặt):**

| Hạng | A — `search()` (không filter) | B — `search_with_filter(customer_role="buyer")` |
|---|---|---|
| 1 | **`k4-shipping-policy` (role=`both`) — score 0.770 ✅ đúng** | `k4-payment-methods` (buyer) — score 0.582 ❌ sai |
| 2 | `k4-shipping-policy` (role=`both`) — score 0.597 | `k4-returns-policy` (buyer) — score 0.566 ❌ sai |
| 3 | `k4-prohibited-products` (seller) — score 0.582 | `k4-returns-policy` (buyer) — score 0.541 ❌ sai |

→ Câu trả lời đúng nằm trong `k4-shipping-policy`, nhưng tài liệu này gắn `customer_role=both` (áp dụng cho cả người mua lẫn người bán). `search_with_filter()` so khớp **bằng chính xác** (`record["metadata"].get(key) == value`), nên lọc `customer_role="buyer"` **không khớp** với giá trị `"both"` — toàn bộ `k4-shipping-policy` bị loại khỏi tập ứng viên, top-3 kết quả B **không còn chunk nào đúng** dù không filter thì trả lời đúng ngay hạng 1. **Đây là đánh đổi recall thật của việc lọc theo equality strict: filter chỉ nên áp dụng khi câu hỏi đặc thù cho đúng 1 vai trò (như câu 2 — "quy định dành cho người bán"), không nên áp dụng mặc định cho mọi câu hỏi có nhắc "người mua"/"người bán", vì sẽ loại nhầm các tài liệu `customer_role=both` vốn áp dụng cho cả hai.** Hướng khắc phục nếu triển khai thật: đổi điều kiện lọc thành `value in (target, "both")` thay vì so khớp tuyệt đối.

**Lọc bằng metadata có giúp ích không? Ở câu hỏi nào?**
> Có, nhưng có điều kiện. Ở câu 2 filter giúp ích rõ (xem A/B #1) đúng như yêu cầu riêng của K4 (≥1/5 câu cần `metadata_filter`). Tuy nhiên A/B #2 cho thấy filter không phải lúc nào cũng nên dùng: nếu áp filter tràn lan theo vai trò suy đoán từ câu hỏi, nhóm có nguy cơ loại nhầm các tài liệu `customer_role=both` chứa đúng câu trả lời — bài học là chỉ filter khi câu hỏi **thực sự đặc thù cho một vai trò** (ví dụ hỏi thẳng về nghĩa vụ người bán), còn lại nên ưu tiên `search()` không filter hoặc mở rộng điều kiện lọc để bao gồm cả `"both"`.

---

## 4. Thuyết trình (Demo) & Bài học nhóm — Nhóm (5 điểm)

**Những phân tích (insights) hay nhất nhóm sẽ trình bày:**
> 1. Với văn bản chính sách có cấu trúc tiêu đề rõ ràng, chia theo heading (custom) cho *độ tách biệt điểm số* (score gap giữa top-1 và top-2) tốt hơn hẳn so với `FixedSizeChunker`, đặc biệt khi câu hỏi chỉ liên quan tới một mục nhỏ nằm cạnh nhiều mục khác trong cùng tài liệu (câu hỏi 4: 0.31 vs 0.14 điểm cách biệt).
> 2. `SentenceChunker` gần như thất bại trên corpus này (dồn cả tài liệu `k4-prohibited-products` thành 1 chunk 2,416 ký tự) vì nội dung chủ yếu là danh sách gạch đầu dòng, không phải câu văn — cho thấy việc chọn chiến lược chunking phải dựa trên **cấu trúc thật của dữ liệu**, không chỉ dựa vào lý thuyết chung.
> 3. `metadata_filter` theo `customer_role` là công cụ quan trọng để tách hai "góc nhìn" buyer/seller vốn dùng chung nhiều từ khóa (ví dụ "sản phẩm", "hoàn trả") — nếu không lọc, kết quả dễ bị lẫn giữa chính sách dành cho người mua và người bán.

**Bài học rút ra khi so sánh trong nhóm:**
> Cùng một bộ tài liệu, chỉ đổi cách cắt chunk đã làm thay đổi rõ rệt điểm số và đôi khi cả thứ hạng kết quả (câu hỏi 2, 4) — chứng minh chunking không phải bước "phụ" mà ảnh hưởng trực tiếp tới chất lượng RAG. Chiến lược tốt nhất phụ thuộc vào **cấu trúc nguồn dữ liệu** hơn là một công thức chung cho mọi domain.

**Nếu làm lại, nhóm sẽ thay đổi gì trong chiến lược dữ liệu (data strategy)?**
> Với các mục heading chứa danh sách dài (như "Danh mục sản phẩm bị cấm/hạn chế chính" — 19 nhóm), nhóm sẽ thử chia nhỏ hơn nữa theo từng gạch đầu dòng con (hoặc theo cặp "tên nhóm sản phẩm — mô tả") thay vì giữ nguyên cả heading làm một chunk, để tăng độ chính xác cho các câu hỏi chỉ cần một chi tiết nhỏ trong danh sách lớn (xem phân tích lỗi bên dưới).

### Chuẩn bị Hỏi–Đáp (Q&A)

**1. Chiến lược nào có thể tái dùng khi đổi domain (khác chính sách TMĐT)?**
> - **`RecursiveChunker` tái dùng tốt nhất** — không phụ thuộc cấu trúc domain cụ thể: nó tự "hạ cấp" qua `\n\n` → `\n` → `. ` → `" "` → `""`, luôn có phương án cuối (cắt cứng theo ký tự) nên chạy được trên bất kỳ văn bản nào, kể cả không có cấu trúc rõ ràng (chat log, transcript). Đây cũng là lý do các thư viện production như LangChain chọn `RecursiveCharacterTextSplitter` làm mặc định.
> - **`HeadingChunker` (chiến lược của tôi) chỉ tái dùng được khi domain mới cũng có cấu trúc tiêu đề tường minh** — ví dụ tài liệu kỹ thuật, FAQ có heading, hoặc văn bản luật (đổi regex từ `^#{1,3}\s+` sang pattern kiểu `^Điều \d+\.` là dùng lại được ngay). Nếu domain là văn bản thô không có tiêu đề (transcript cuộc gọi, review sản phẩm), `HeadingChunker` sẽ không tìm thấy heading nào và fallback trả nguyên văn bản — mất tác dụng, lúc đó nên chuyển sang `RecursiveChunker` hoặc `SentenceChunker`.
> - **`FixedSizeChunker` luôn chạy được ở mọi domain** (an toàn tuyệt đối) nhưng chất lượng thấp nhất trong 4 chiến lược đã thử — chỉ nên dùng làm baseline đối chứng, không nên dùng production.

**2. Metadata filter giảm nhiễu ở đâu?**
> Ở A/B #1 (câu 2, mục 3): khi 2+ tài liệu dùng chung từ vựng ("sản phẩm", "hoàn trả"...) nhưng khác đối tượng áp dụng, similarity thuần không phân biệt được — filter theo `customer_role` loại đúng loại nhiễu "lệch vai trò" này. Số liệu thật: không filter, hạng 3 bị `k4-returns-policy` (buyer, không liên quan) chen vào với score 0.545, sát nút 2 kết quả đúng; có filter, hạng 3 được thay bằng chunk seller khác liên quan hơn.

**3. Đánh đổi recall khi filter là gì?**
> Ở A/B #2 (câu 3, mục 3): filter dùng so khớp **bằng chính xác** (`== value`), nên khi metadata có giá trị gộp như `customer_role="both"`, lọc `customer_role="buyer"` sẽ **loại nhầm** các tài liệu áp dụng cho cả hai vai trò. Số liệu thật: câu 3 không filter trả lời đúng ngay hạng 1 (`k4-shipping-policy`, score 0.770); lọc `customer_role="buyer"` loại sạch tài liệu đó khỏi top-3, mọi kết quả B đều sai chủ đề. Kết luận rút ra: filter chỉ nên dùng khi câu hỏi **đặc thù cho đúng 1 vai trò**, không nên áp filter mặc định theo mọi từ khóa "người mua"/"người bán" xuất hiện trong câu hỏi — hoặc phải đổi logic lọc thành "match target hoặc both" thay vì so khớp tuyệt đối.

---

## 5. Phân Tích Lỗi (Failure Analysis)

**Câu hỏi nào mà quá trình truy xuất gặp thất bại?**
> Câu hỏi 2 — "Shopee cấm người bán đăng bán những loại vũ khí nào?" — không thất bại hoàn toàn (vẫn có chunk liên quan trong top-3 ở cả hai chiến lược) nhưng **không đạt điểm tuyệt đối**: thông tin chi tiết nhất (danh sách cụ thể "súng, dao, kiếm, hơi cay, dùi cui, tay đấm") nằm ở hạng 2–3, còn top-1 chỉ là đoạn mở đầu chung chung ("Shopee nghiêm cấm đăng bán các nội dung: phản động, chống phá, bài xích tôn giáo, khiêu dâm, bạo lực...") không nhắc trực tiếp tới "vũ khí".

**Tại sao?**
> Nguyên nhân kép:
> 1. *Chunk quá lớn / gộp nhiều chủ đề*: mục "Danh mục sản phẩm bị cấm/hạn chế chính" trong `k4-prohibited-products` liệt kê 19 nhóm sản phẩm khác nhau (vũ khí, ma túy, thuốc lá, hóa chất...) trong **một heading duy nhất**, nên dù `HeadingChunker` giữ nguyên cấu trúc heading, chunk kết quả vẫn quá dài và "vũ khí" chỉ là một trong nhiều cụm từ cạnh tranh sự chú ý của embedding, làm loãng độ liên quan so với câu hỏi cụ thể.
> 2. *Trùng lặp nội dung giữa 2 tài liệu*: cả `k4-seller-listing` (mục "Sản phẩm bị cấm đăng bán") và `k4-prohibited-products` đều nói về hàng cấm nhưng ở mức độ chi tiết khác nhau — mô hình embedding xếp hạng đoạn mở đầu ngắn, chung chung của `k4-seller-listing` cao hơn đoạn chi tiết dài của `k4-prohibited-products`, có thể vì câu hỏi ngắn "tương đồng cấu trúc" với câu mở đầu ngắn hơn là với một đoạn liệt kê dài.

**Đề xuất cải thiện?**
> - Chia nhỏ hơn nữa các heading chứa danh sách dài — ví dụ tách theo từng gạch đầu dòng con hoặc nhóm 3-4 mục/chunk — để mỗi chunk tập trung vào một nhóm sản phẩm cụ thể (vd. một chunk riêng cho "Vũ khí và sản phẩm giống vũ khí").
> - Thêm trường metadata `subcategory` (vd. `prohibited-weapons`, `prohibited-drugs`) cho các đoạn con để `search_with_filter()` có thể thu hẹp phạm vi hơn nữa khi câu hỏi đã nêu rõ loại sản phẩm.
> - Cân nhắc tăng `top_k` lên 5 cho các câu hỏi thuộc `category=listing` (nội dung dạng danh sách dài, nhiều tài liệu trùng chủ đề) để tăng khả năng phần thông tin chi tiết nằm trong tầm quan sát của agent, thay vì chỉ dựa vào top-3.

---

## Tự Đánh Giá (Phần Nhóm)

| Tiêu chí | Điểm tự đánh giá |
|----------|-------------------|
| Lựa chọn tài liệu (Document Set Quality) | 9 / 10 |
| Thiết kế chiến lược (Strategy Design) | 13 / 15 |
| Chất lượng truy xuất (Retrieval Quality) | 8 / 10 |
| Thuyết trình (Demo) | 5 / 5 |
| **Tổng phần nhóm** | **35 / 40** |
