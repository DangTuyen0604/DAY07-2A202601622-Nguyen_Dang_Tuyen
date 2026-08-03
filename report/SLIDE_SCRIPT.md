# Kịch bản thuyết trình Lab 7 — Nhóm F2, lớp K4

## Slide 1 — Mở đầu (15 giây)

Chào thầy/cô và các bạn. Nhóm F2 trình bày hệ thống RAG tra cứu chính sách
thương mại điện tử, tập trung vào ảnh hưởng của chunking strategy và metadata
filter tới chất lượng retrieval.

## Slide 2 — Phạm vi dữ liệu (35–45 giây)

Corpus gồm 7 tài liệu công khai, tổng cộng 135.735 ký tự, lấy từ Shopee Help
Center và trang chính sách của Tiki. Nội dung bao phủ năm nhóm: trả hàng, đăng
bán, thanh toán, vận chuyển và quyền riêng tư. Tất cả tài liệu đều có URL nguồn,
ngày lấy và phiên bản; corpus không chứa dữ liệu riêng tư.

## Slide 3 — Metadata schema (30–40 giây)

Mỗi chunk nhận toàn bộ metadata của tài liệu gốc và thêm chunk_index. Hai trường
quan trọng nhất là customer_role để tách buyer, seller, both và category để lọc
theo nghiệp vụ. Metadata filter được áp dụng trước similarity search, nên nó giảm
tập ứng viên nhưng cũng có thể làm mất recall nếu lọc quá chặt.

## Slide 4 — Strategy của Nguyễn Kim Quý (60–90 giây)

Quý trình bày HeadingChunker: nhận diện Markdown heading và tiêu đề điều khoản,
gộp mục quá ngắn, recursive split mục quá dài và gắn lại heading vào từng mảnh.
Điểm mạnh là giữ một section chính sách thành đơn vị ngữ nghĩa. Điểm yếu là phụ
thuộc cấu trúc nguồn và section lớn vẫn có thể chứa nhiều ý.

## Slide 5 — Strategy của Nguyễn Đăng Tuyên (90–120 giây)

Em là Nguyễn Đăng Tuyên. Strategy của em là RecursiveChunker với chunk_size 500.
Thuật toán ưu tiên đoạn trống, dòng mới, kết thúc câu, khoảng trắng và cuối cùng
mới hard split. Em chọn strategy này vì cấu trúc tài liệu không hoàn toàn đồng
nhất và Recursive không phụ thuộc hoàn toàn vào heading.

Trên corpus hiện tại, strategy tạo 386 chunk với độ dài trung bình 349,3 ký tự.
Ưu điểm là giữ ranh giới tự nhiên và tái dùng tốt khi đổi domain. Hạn chế là chưa
có overlap và chunk con có thể mất heading của section.

## Slide 6 — So sánh (45–60 giây)

Bốn strategy được chạy trên cùng corpus, năm query và LocalEmbedder đa ngữ.
Fixed, Heading và Recursive cùng đạt bốn answer-marker hit trong top-3; Sentence
đạt hai. Không có strategy thắng tuyệt đối: Heading chỉ cần 225 chunk và đưa Q5
lên rank 1, còn Recursive đưa Q3 lên rank 1 và tổng quát hơn khi đổi domain.

## Slide 7 — A/B metadata filter (45–60 giây)

Với query vũ khí dành cho người bán, filter customer_role=seller giảm ứng viên
từ 386 xuống 82, loại chunk shipping ở top-3 và chỉ giữ tài liệu seller. Tuy
nhiên, top-3 vẫn chưa chứa mục 4.5 về vũ khí. Filter giảm nhiễu theo phạm vi
nhưng không thay thế ranking ở mức chunk.

Đánh đổi recall là equality filter. Nếu lọc buyer, tài liệu mang role=both cũng
bị loại dù vẫn áp dụng cho người mua.

## Slide 8 — Failure case (45–60 giây)

Query hỏi danh sách vũ khí cấm. Recursive lấy đúng tài liệu nhưng top-1 là phần
đối tượng/phạm vi áp dụng với score 0,6197; mục 4.5 chứa súng, dao, cung nỏ và
hơi cay không nằm trong top-3. Đây là bằng chứng rằng đúng doc_id và score cao
chưa đủ. Cả bốn strategy đều miss, nên hướng sửa là gắn heading, query expansion
và hybrid lexical reranking.

## Slide 9 — Demo live bằng chat (60–90 giây)

Mở hai terminal trước khi thuyết trình. Cả hai đặt
`EMBEDDING_PROVIDER=local`. Terminal thứ nhất chạy
`.\\.venv\\Scripts\\python.exe bench.py` để chứng minh pipeline benchmark hoạt
động. Terminal thứ hai chạy `chat.py` với `CHAT_STRATEGY=recursive`.

Nhập số 4 để chọn chính xác query Google Pay đã chốt. Bạn cũng có thể gõ đầy đủ:
Giới hạn giá trị đơn hàng khi thanh toán bằng Google Pay trên Shopee là bao
nhiêu?

Chatbot phải hiển thị câu trả lời trích từ context, metadata filter, top-3,
score, doc_id, chunk_index và cờ evidence. Q4 cho thấy strategy cá nhân của Tuyên
đưa đúng chunk Google Pay lên rank 1 với score 0,8080. Khi context thiếu answer
marker như Q2, chatbot từ chối trả lời thay vì bịa đáp án.

## Slide 10 — Kết luận và Q/A

Recursive tái dùng tốt hơn khi đổi domain; Heading tốt khi nguồn có cấu trúc rõ.
Filter giảm nhiễu sai vai trò nhưng có thể giảm recall do equality strict. Hướng
phát triển là Heading-aware Recursive, overlap nhỏ và hybrid reranking theo thực
thể hoặc số liệu.

Thông điệp cuối: chunk đúng chủ đề chưa chắc chứa đáp án; phải chấm bằng chứng ở
mức chunk.
