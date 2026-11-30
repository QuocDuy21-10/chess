# Nghiên cứu: Chọn nền văn minh — Đại Việt, Trung Quốc, Ai Cập

Ngày: 2026-11-30
Trạng thái: tài liệu nghiên cứu (chưa phải spec, chưa có code). Dùng làm đầu vào cho bước thiết kế.

## 0. Tóm tắt

Trước ván cờ, mỗi người chơi chọn một nền văn minh. Mỗi nền văn minh có bộ 6 quân riêng, khung cảnh riêng và nhạc
nền riêng. Hai người chọn khác nhau thì mỗi người nghe nhạc của mình. Đợt đầu có ba nền văn minh:

| Nền văn minh | Thời kỳ đề xuất | Ý tưởng chủ đạo | Nhạc nền |
|---|---|---|---|
| **Đại Việt** | Nhà Trần, thế kỷ 13–14 | Hào khí Đông A, ba lần thắng Nguyên–Mông, voi chiến, thiền phái Trúc Lâm, gốm hoa nâu | **Đã chọn:** *Thịnh vượng Việt Nam sáng ngời* (Bùi Trường Linh, 2023), bản không lời. **Còn bản quyền, phải xin phép tác giả** (mục 7.5). Dự phòng khi chưa có phép: Lưu thủy/Hành vân tự phối |
| **Trung Hoa** | Tần (–Hán), 221 TCN trở đi | Đội quân đất nung **trong màu sơn nguyên bản** (chu sa, lục, lam, tím Hán), màu đen của nhà Tần | *Thập diện mai phục* (tỳ bà, tả trận Cai Hạ 202 TCN), *Lưu thủy* (cổ cầm), *Mạt lỵ hoa*; biên chung, cổ cầm, tỳ bà, sáo |
| **Ai Cập** | Tân Vương quốc (~1550–1070 TCN), thời Ramesses II | Pharaoh vương miện xanh, chiến xa, đền Karnak, sông Nile | Giai điệu của Sayed Darwish (mất 1923, đã hết bản quyền), nhịp Saidi; đàn hạc, sistrum, sáo kép arghul, trống khung |

Đã chốt với chủ dự án:

1. **Nhạc:** chỉ dùng giai điệu đã hết bản quyền (public domain), phối/thu âm mới do mình làm, hoặc bản thu có
   giấy phép CC0/CC-BY. Không dùng bài nổi tiếng còn bản quyền, vì site chạy công khai.
2. **Model:** phong cách **tả thực hơn** (không giữ kiểu chibi hiện tại). Đây là hạng mục tốn công nhất (xem mục 6).
3. **Xe Ai Cập là tượng nhân sư biết đi** (chủ dự án quyết định ngày 2026-11-30, thay cho phương án cận vệ khiên lớn).
4. **Nhạc Đại Việt là *Thịnh vượng Việt Nam sáng ngời* bản không lời** (chủ dự án quyết định ngày 2026-11-30). Đây là
   ngoại lệ duy nhất của quyết định 1: bài còn bản quyền, chỉ phát công khai sau khi có giấy phép (mục 7.5).

---

## 1. Ràng buộc từ code hiện tại (quan sát ngày 2026-11-30)

- **Quân cờ là nhân vật có xương và hoạt ảnh**, không phải tượng tĩnh. Mỗi `.glb` có 5 clip `idle / walk / attack / hit /
  die` theo hợp đồng clip trong `docs/superpowers/specs/2026-11-19-character-pieces-design.md` (lúc 0.6 của `attack`
  là thời điểm trúng đòn). Mỗi bộ văn minh mới cần **6 nhân vật đã rig và có đủ 5 clip** (cộng ngựa, voi, chiến xa).
- **Màu đội:** `GlbPiece.tsx` sơn lại vùng màu magenta thành màu đội (`TEAM`). Hai người **cùng chọn một nền văn minh**
  vẫn phải phân biệt được hai bên, nên mỗi model mới cần chừa **một vùng vải/khiên để nhuộm màu đội**.
- **Kích thước:** model hiện nặng khoảng 210 KB mỗi file (meshopt + webp 512). Chiều cao quy chuẩn `HEIGHT` trong
  `models.ts` (tốt 0.9 ô … vua 1.55 ô). Voi, chiến xa phải nằm gọn trong một ô.
- **Khung cảnh:** chỉ có một sân đá (`Courtyard.tsx`, `PALETTE`, `COURTYARD`), có cờ, lò lửa.
- **Nhạc:** một file `music.mp3` (1.7 MB, 128 kbps) phát qua `<audio>`, giảm âm lượng khi đánh nhau (`duck`) và khi tạm dừng.
- **Ba chế độ chơi:** `local` (hai người một máy), `online`, `computer`. "Mỗi người nghe nhạc riêng" tự nhiên với
  `online` (mỗi người một máy). Với `local` cần quyết định ở bước thiết kế (xem mục 8).
- **Ràng buộc nguyên bản** (`2026-11-11-playable-core-design.md`): không dùng tên, thiết kế nhân vật, huy hiệu hay
  "miếng hài" đặc trưng của game khác. Ví dụ đã loại: quân Xe là **tòa tháp gạch biến hình** thành người khổng lồ đá
  (dấu ấn của Battle Chess). Chủ dự án đã chọn Xe Ai Cập là **nhân sư biết đi**. Để giữ khoảng cách với "miếng hài" kia:
  nhân sư là nhân sư từ đầu đến cuối (đi, vồ như sư tử), **không có cảnh tháp/tượng nứt ra rồi biến hình**.
- **Không bạo lực máu me:** chém, ngã, không có máu (giữ như hiện tại).

## 2. Nguyên tắc chung cho cả ba bộ

1. **Một thời kỳ chính cho mỗi bộ.** Trang phục, vũ khí, kiến trúc lấy từ cùng một thời kỳ để bộ quân thống nhất.
   Hoa văn của thời kỳ khác chỉ dùng làm trang trí (ví dụ hoa văn trống đồng Đông Sơn trên khiên lính Trần).
2. **Ánh xạ quân cờ vào vai trò thật của xã hội đó**, có tham chiếu cờ tướng. Người Việt và người Hoa quen cờ tướng:
   quân **Xe** của cờ tướng (車) chính là chiến xa, **Tượng** là voi. Quân Tượng (bishop) trong cờ vua cũng có gốc từ
   *al-fil* (voi) trong tiếng Ả Rập.
3. **Quân Tượng (bishop) là tu sĩ/quân sư**, "tấn công" bằng ánh sáng/phép, giống bishop hiện tại (vòng sáng phát
   quang, không phải hạt). Tránh để hình tượng thần linh/Phật trực tiếp đánh nhau.
4. **Hình mẫu, không phải người thật.** Vua/hoàng hậu là hình mẫu "vua Trần", "pharaoh" chứ không gắn tên một nhân vật
   lịch sử cụ thể, để tránh tranh cãi về độ chính xác chân dung.
5. **Độ tin cậy của tư liệu không đều:** Ai Cập và Tần có hiện vật, tượng mẫu dày đặc. **Trang phục quân đội nhà Trần
   gần như không còn hiện vật**; phần lớn hình ảnh trên mạng là phục dựng hoặc tranh vẽ của họa sĩ. Tài liệu dưới đây
   ghi rõ đâu là **[có nguồn]**, đâu là **[phục dựng/đề xuất]**.

---

## 3. Đại Việt — nhà Trần (1225–1400)

### 3.1 Vì sao chọn nhà Trần

- Ba lần kháng chiến chống Nguyên–Mông (1258, 1285, 1287–88). Quân Trần chủ yếu là bộ binh giáp nhẹ, mạnh về thủy chiến
  [có nguồn: Wikipedia "Trần dynasty military tactics and organization"].
- Truyền thống lính thích hai chữ "Sát Thát" (殺韃) lên cánh tay năm 1285 [có nguồn: SGK Lịch sử 7; Wikipedia]. Mức độ
  phổ biến (mọi lính hay một bộ phận) chưa chắc chắn.
- Năm 1258 vua Trần Thái Tông cưỡi voi đốc chiến ở trận Bình Lệ Nguyên [có nguồn: Wikipedia, cần đối chiếu Toàn thư].
- Vua Trần Nhân Tông lập thiền phái Trúc Lâm Yên Tử, một dòng thiền thuần Việt [kiến thức phổ thông, chưa tra nguồn
  trong đợt này].
- Tháp Phổ Minh (Nam Định) xây năm 1305, 14 tầng, đỉnh hình búp sen, chân tháp có đôi rồng đá [có nguồn: Tiền Phong, mia.vn].
- Rồng thời Trần **thân mập, khỏe, vòi ngắn, mép lửa thưa dần**, khác rồng Lý thanh mảnh, uốn mềm [có nguồn: Tuổi Trẻ,
  lsvn.vn dẫn *Hoa văn Việt Nam* của Nguyễn Du Chi]. Đây là chi tiết nhận diện rất tốt cho hoa văn trên áo vua, khiên, mái.

### 3.2 Bộ quân

| Quân | Hình tượng | Trang phục & đạo cụ | Đòn đánh / trúng đòn / gục | Nguồn |
|---|---|---|---|---|
| **Tốt** | Lính bộ "Sát Thát" | Khăn quấn đầu hoặc mũ trụ da/đồng đơn giản, áo ngắn chẽn, đai vải, quần xắn, chân đất hoặc dép cỏ; giáo dài, khiên mây (vùng nhuộm màu đội); hình xăm chữ trên cánh tay | Lùi giáo sau khiên → đâm / lùi sau khiên / ngã nghiêng | Giáp nhẹ, giáo: [có nguồn]; khiên mây, khăn: [phục dựng] |
| **Xe** | Voi chiến có bành | Voi đeo bành gỗ sơn son, nài voi + một lính cầm giáo; vải phủ lưng voi (nhuộm màu đội); hoa văn trống đồng trên bành | Voi chồm, vòi quật / voi lùi lắc đầu / voi quỳ, nài gục | Voi chiến thời Trần: [có nguồn]; bành, vải phủ: [phục dựng] |
| **Mã** | Kỵ binh Trần | Ngựa nhỏ vùng nhiệt đới, yên vải; kỵ sĩ mũ trụ đồng, áo giáp vảy, phác đao hoặc giáo | Hạ đao, ngựa lao tới / ngựa chồm / ngựa quỳ, kỵ sĩ gục | Chủ yếu là [phục dựng] (tranh của Jack Huang trên ArtStation, không phải hiện vật) |
| **Tượng** | Thiền sư Trúc Lâm | Áo nâu sồng hoặc cà sa, đầu cạo, tràng hạt, tích trượng; khi đánh: vầng sáng hình hoa sen | Giơ tích trượng → vầng sen sáng / loạng choạng tựa trượng / ngồi sụp xuống | Trúc Lâm: [có nguồn]; tạo hình: [đề xuất] |
| **Hậu** | Hoàng hậu Trần | Áo giao lĩnh (cổ chéo), váy dài, đai lưng thắt, tóc vấn cài trâm phượng; tay cầm quạt | Phẩy quạt → luồng gió/ánh sáng / lùi, giơ tay che / quỵ gối | Chưa có tư liệu chi tiết về trang phục hoàng hậu Trần; nên tham khảo dự án phục dựng triều Trần của Lê Long Dũng (Tuổi Trẻ 2021) [phục dựng] |
| **Vua** | Vua Trần đốc chiến | Đại lễ: áo Cổn, mũ Miện [có nguồn: Vietnamnet]. Bản ra trận (đề xuất cho quân cờ): mũ trụ, áo bào thêu **rồng Trần thân mập**, giáp ngực, kiếm | Giơ kiếm → chém xuống / lùi, áo bào bay / ngã sấp, áo bào phủ lưng | [có nguồn] + [phục dựng] |

Lưu ý nhạy cảm: "Sát Thát" nghĩa đen là "giết giặc Thát (Mông Cổ)". Trong game online quốc tế nên cân nhắc thể hiện hình
xăm dạng hoa văn cách điệu, không cần chữ đọc được.

### 3.3 Màu sắc và hoa văn

- **Màu:** đỏ son (sơn ta), đen sơn mài, vàng thếp, nâu đồng (đồng thau trống đồng), **gốm hoa nâu thời Trần**
  (họa tiết nâu trên nền ngà, hợp với bàn cờ ngà/óc chó hiện có), men ngọc (celadon) Lý–Trần.
- **Hoa văn:** rồng Trần thân mập; hoa sen (Phật giáo); chim Lạc và mặt trời nhiều cánh của trống đồng Đông Sơn
  (vòng chim Lạc bay ngược chiều kim đồng hồ, hoa văn răng cưa, vòng tròn chấm giữa, chữ S) [có nguồn: Đại Đoàn Kết,
  Bảo tàng Lịch sử Quốc gia].

### 3.4 Khung cảnh

Sân hành cung thời Trần bên sông, sương sớm:

- Sân lát gạch hoa sen Lý–Trần; mái ngói mũi sen/mũi hài, trên nóc có **tượng uyên ương** và đầu rồng. Uyên ương trên mái
  có ở công trình thế kỷ 10–15, ví dụ ngói mũi sen ở di tích Trần Tam Đường [có nguồn: Bảo tàng Lịch sử Quốc gia].
- Điểm nhấn xa: **tháp Phổ Minh** đỉnh búp sen.
- Nền: núi đá vôi trong sương (vùng Tràng An–Hoa Lư), hồ sen, bụi tre.
- Mép nước: hàng **cọc gỗ Bạch Đằng** nhô lên.
- Thay lò lửa hiện tại bằng **trống đồng** trên bệ và đèn dầu.

### 3.5 Nhạc nền

**Đã chọn: *Thịnh vượng Việt Nam sáng ngời*, bản không lời.**

- **Tác giả:** Bùi Trường Linh (buitruonglinh), tự sáng tác và tự hát. Phát hành dạng single ngày **2023-09-01** sau
  chương trình *Big Song Big Deal* [có nguồn: Wikipedia tiếng Việt]. Khối Văn nghệ sĩ Việt Nam hát bài này trong lễ diễu
  binh, diễu hành **Đại lễ 80 năm Quốc khánh (2025-09-02)** [có nguồn: Báo Lâm Đồng, Lao Động].
- **Chất liệu:** tác giả nói đây là lần đầu anh dùng chất liệu văn hóa truyền thống và dân gian; lời kể lại lịch sử
  dựng nước, giữ nước qua nhiều thời kỳ [có nguồn: Báo Lâm Đồng]. Hợp với ý "cổ kim" của bộ Đại Việt, dù bài là nhạc
  hiện đại chứ không phải nhạc thời Trần.
- **Bản quyền:** tác giả còn sống, tác phẩm được bảo hộ đến 50 năm sau khi tác giả mất. **Bỏ lời không làm mất bản
  quyền**: giai điệu chính là tác phẩm. Không tìm thấy tuyên bố nào cho dùng miễn phí. Kênh YouTube chính thức có ghi địa
  chỉ liên hệ cho việc bản quyền. Cách xin phép ở mục 7.5.
- **Khi chưa có giấy phép:** bộ Đại Việt vẫn phát được với bản tự phối *Lưu thủy/Hành vân* dưới đây, nên tính năng không
  bị chặn vì chờ giấy phép.

Các phương án public domain (giữ làm dự phòng):

| Lựa chọn | Đặc điểm | Tình trạng bản quyền |
|---|---|---|
| **Lưu thủy / Hành vân** (bài bản nhạc lễ, nhạc cung đình cổ) | Trang trọng, nhịp vừa, rất "Việt", hợp thời phong kiến | Bài bản cổ khuyết danh → giai điệu thuộc public domain. Bản phối và bản thu hiện đại vẫn có bản quyền: phải tự phối/tự thu |
| **Trống cơm** (dân ca Bắc Bộ/quan họ) | Vui, quen tai, dễ nhận ra | Dân ca, chưa thấy ai nhận là tác giả [Sài Gòn Giải Phóng; Lao Động]. Phối mới thì an toàn |
| **Lý ngựa ô** (dân ca Nam Bộ/Trung Bộ) | Nhịp phi ngựa, sôi nổi | Dân ca. Nhưng là giai điệu phương Nam và muộn hơn thời Trần, nên chỉ là phương án phụ |
| *Bèo dạt mây trôi* | Trữ tình | **Cần xác minh** nguồn gốc dân gian trước khi dùng |

- **Nhạc cụ:** đàn tranh (ngũ cung), đàn bầu (độc huyền), sáo trúc, đàn nguyệt, trống (trống cơm, trống chầu), mõ, chuông.
- **Thang âm:** ngũ cung Hò–Xự–Xang–Xê–Cống [có nguồn: Transparent Language blog]. Muốn có màu "hào khí" thì dùng trống
  trận dồn ở đoạn cao trào.
- Ba di sản UNESCO có thể làm chất liệu tham khảo: nhã nhạc cung đình Huế (2003), quan họ Bắc Ninh (2009), ca trù (2009).
  Nhã nhạc là của nhà Nguyễn, muộn hơn nhà Trần, nên chỉ mượn màu âm, không gọi là "nhạc thời Trần".
- **Bản thu CC sẵn có:** không tìm được bản thu đàn bầu/đàn tranh nào có giấy phép mở đáng tin. Album đàn bầu của Phạm Đức
  Thành ghi "all rights reserved". Đại Việt **cần tự phối** hoặc **thuê nghệ sĩ thu âm** (xem mục 7).

---

## 4. Trung Hoa — nhà Tần (221–206 TCN), mở rộng sang Hán

### 4.1 Vì sao chọn Tần

- **Đội quân đất nung** là hình ảnh quân đội cổ Trung Hoa được nhận ra nhiều nhất thế giới. Nó cũng là một "đội quân
  tượng" xếp hàng, rất giống bàn cờ.
- Điểm nhấn ít người biết: tượng **vốn được sơn màu rực rỡ** bằng chu sa (đỏ), oxit sắt (đỏ sẫm), malachite (lục),
  azurite (lam), than (đen), trắng xương và **tím Hán** (sắc tố nhân tạo), sơn trên một lớp sơn mài [có nguồn: Met
  Museum, Wikipedia, báo cáo Bavarian State Office 2005]. Bộ quân Tần sơn màu nguyên bản vừa có cơ sở khảo cổ vừa lạ mắt.
- Nhà Tần theo **"thủy đức", lấy màu đen** làm màu triều đại [có nguồn: Wikipedia "Color in Chinese culture";
  bảo tàng Lam, Wake Forest].

**Lưu ý chính xác:** Tần Thủy Hoàng **bỏ lễ phục miện phục** của nhà Chu, thay bằng lễ phục đen tuyền (*quân huyền*
袀玄). Mũ miện 12 chuỗi ngọc là của nhà Hán, khôi phục thời Hán Minh Đế (57–75) [có nguồn: Wikipedia "Mianfu",
"Mianguan"]. Nếu muốn ông vua đội mũ miện kinh điển thì gọi bộ quân là **"Tần–Hán"**. Muốn đúng tuyệt đối thì vua mặc
áo đen, không đội miện.

Phương án khác: nhà **Đường** (giáp *minh quang* có hộ vai hình đầu thú, bụng có mặt thú *futun*, mũ trụ hình thú,
màu sắc tươi) [có nguồn: Orientations, Wikipedia]. Đẹp, nhưng kém nhận diện hơn tượng đất nung.

### 4.2 Bộ quân

| Quân | Hình tượng | Trang phục & đạo cụ | Đòn đánh / trúng đòn / gục | Nguồn |
|---|---|---|---|---|
| **Tốt** | Bộ binh mặc giáp | Áo dài tới gối, giáp phiến (lamellar) che ngực, búi tóc lệch, giày mũi vuông; kích (戟) hoặc nỏ. Vải áo nhuộm màu đội | Đâm kích / lùi / ngã ngửa | Các loại tượng: bộ binh có/không giáp, cung thủ quỳ (giáp phiến da) [có nguồn: Wikipedia, travelchinaguide] |
| **Xe** | Chiến xa (車) — đúng quân Xe cờ tướng | Xe gỗ hai bánh, ngựa kéo (rút gọn 2 con cho vừa ô), người đánh xe đội mũ dài, giáp nặng, hai tay giang ra cầm cương; lính cầm qua đứng sau | Ngựa lao, lính đâm qua / xe khựng, ngựa hí / xe đổ nghiêng | Người đánh xe mũ dài, giáp nặng, tay cầm cương [có nguồn: Discover, Smarthistory] |
| **Mã** | Kỵ binh Tần | Mũ tròn nhỏ (pillbox), áo giáp ngắn khoác ngoài áo dài, váy xếp ly cho dễ cưỡi; ngựa có yên | Kỵ sĩ vung kiếm / ngựa chồm / ngựa quỵ | [có nguồn: Met Museum, Wikipedia] |
| **Tượng** | Phương sĩ / quân sư | Áo bào rộng tay, mũ cao, cầm thẻ tre hoặc quạt lông; đòn đánh là vòng bát quái phát sáng. Gợi ý: phương sĩ Từ Phúc đi tìm thuốc trường sinh cho Tần Thủy Hoàng | Vẽ bùa → vòng sáng / loạng choạng / ngồi gục | [đề xuất] |
| **Hậu** | Hoàng hậu Hán | Thâm y (深衣) nhiều lớp, cổ chéo, tay áo rộng, búi tóc cao cài trâm. **Phượng quan** (mũ phượng) xuất hiện từ thời Đường, nổi bật nhất thời Minh [có nguồn: Wikipedia "Fengguan"] | Phất tay áo → dải lụa sáng / lùi, che mặt / quỵ | Sử sách không ghi Tần Thủy Hoàng lập hoàng hậu [kiến thức phổ thông, cần kiểm tra], nên quân Hậu lấy từ thời Hán [đề xuất] |
| **Vua** | Hoàng đế | Bản Tần: lễ phục đen tuyền viền đỏ, kiếm đồng dài, ngọc bội. Bản Tần–Hán: thêm mũ miện 12 chuỗi ngọc trắng, áo có **Thập nhị chương** (12 họa tiết) | Rút kiếm → chém / lùi / ngã | [có nguồn] |

### 4.3 Màu sắc và hoa văn

- **Màu:** đen (Tần), đỏ chu sa, lục malachite, lam azurite, **tím Hán**, đồng thau, sơn mài đen-đỏ.
- **Hoa văn:** vân mây (云纹), quỳ long, thao thiết trên đồ đồng, ngói đang tròn (瓦当) có chữ và vân mây.

### 4.4 Khung cảnh

- Nền đài đất nện (hangtu) cao, cột sơn mài đen-đỏ, mái ngói xám có ngói đang tròn.
- Hai bên bàn cờ là **hàng tượng đất nung xếp thẳng như hố số 1**, làm "khán giả".
- Nền xa: tường thành nối dài trên núi (Tần nối các đoạn trường thành), cờ đen, đỉnh đồng, chuông đồng.
- **Tránh Tử Cấm Thành** (đó là nhà Minh–Thanh, lệch thời kỳ).
- Tài sản quét 3D: không tìm được bản quét tượng đất nung nào mang CC0/CC-BY.

### 4.5 Nhạc nền

| Lựa chọn | Đặc điểm | Tình trạng bản quyền |
|---|---|---|
| **Thập diện mai phục** (十面埋伏, tỳ bà) | Tả trận Cai Hạ năm 202 TCN giữa Hạng Vũ và Lưu Bang, **đúng giai đoạn Tần–Hán**, rất kịch tính, hợp với game đánh trận. Bản in sớm nhất năm 1818 (Hoa Thu Bình) [có nguồn: Wikipedia] | Giai điệu public domain. Bản thu hiện đại có bản quyền |
| **Lưu thủy / Cao sơn lưu thủy** (cổ cầm) | Bản Lưu thủy của Quản Bình Hồ được gửi lên tàu Voyager năm 1977 [có nguồn: Wikipedia] | Giai điệu cổ: public domain. **Bản thu Voyager của Quản Bình Hồ không phải public domain** |
| **Mạt lỵ hoa** (茉莉花, dân ca) | Dễ nhận ra nhất, khuyết danh, thường xếp vào thời Càn Long (thế kỷ 18) [có nguồn: Wikipedia] | Public domain |

- **Nhạc cụ:** cổ cầm, tỳ bà, sáo (địch), tiêu, sênh, **biên chung** (chuông đồng thời Chiến Quốc, hợp màu Tần), trống lớn.
- **Thang âm:** ngũ cung cung–thương–giốc–chủy–vũ.
- **Bản thu CC sẵn có:** Silverman Sound có bộ nhạc nhị hồ/cổ tranh ghi giấy phép CC BY 4.0 (cần kiểm tra từng bài).
  GarageBand (có sẵn trên Mac) có nhạc cụ tỳ bà, nhị hồ, bộ gõ Trung Hoa và khoảng 300 loop (cổ tranh, sáo, dương cầm)
  từ bản cập nhật 2016 [có nguồn: Apple Newsroom].

---

## 5. Ai Cập — Tân Vương quốc (~1550–1070 TCN)

### 5.1 Vì sao chọn Tân Vương quốc

Đây là thời kỳ của Ramesses II, Tutankhamun, Nefertiti, chiến xa và thanh kiếm khopesh, tức là hình ảnh "Ai Cập cổ đại"
quen thuộc nhất. Tư liệu hiện vật và tượng mẫu rất dày.

### 5.2 Bộ quân

| Quân | Hình tượng | Trang phục & đạo cụ | Đòn đánh / trúng đòn / gục | Nguồn |
|---|---|---|---|---|
| **Tốt** | Lính giáo | Cởi trần, váy linen trắng, tóc ngắn/khăn; khiên da bò đầu tròn (vùng nhuộm màu đội), giáo đồng. Mẫu trực tiếp: **40 tượng gỗ lính giáo trong mộ Mesehti**, xếp 10 hàng × 4 như một đội hình | Đâm giáo / lùi sau khiên / ngã nghiêng | [có nguồn: Wikipedia "Mesehti", Global Egyptian Museum] |
| **Xe** | **Nhân sư biết đi** (quyết định của chủ dự án) | Thân sư tử, đầu người đội khăn **nemes**, râu giả, rắn uraeus trước trán. Màu theo tượng nhân sư Hatshepsut của Met: đá có sơn, **râu sơn xanh lam, nếp khăn nemes sơn vàng** [có nguồn: Met 31.3.166, 549029]. Vùng nhuộm màu đội: các sọc khăn nemes xen kẽ vàng/màu đội [đề xuất]. Dáng nằm phục khi đứng yên, đứng dậy đi như sư tử. Phải nằm gọn trong một ô (tượng gốc dài gấp đôi chiều cao) | Gầm, vồ bằng chân trước / lùi, cúi đầu / nằm sụp, nứt vỡ thành đá (không có máu). **Không có cảnh tháp/tượng biến hình** (mục 1) | Nhân sư đầu người, khăn nemes, râu giả: [có nguồn: Met]; tạo hình và hoạt ảnh: [đề xuất] |
| **Mã** | Chiến xa | Xe nhẹ hai bánh, **tổ lái hai người**: người đánh xe và cung thủ cầm cung composite, ống tên gắn bên xe. Người Ai Cập hầu như không cưỡi ngựa đánh trận, nên Mã là chiến xa mới đúng | Cung thủ bắn / ngựa chồm / xe lật | [có nguồn: World History, Wikipedia] |
| **Tượng** | Tư tế | Đầu cạo, áo linen trắng, khoác **da báo** (đặc trưng tư tế *sem*), cầm lư hương; đòn đánh là đĩa mặt trời phát sáng | Nâng lư hương → đĩa sáng / loạng choạng / quỳ gục | [đề xuất]; da báo của tư tế sem là kiến thức phổ thông, nên kiểm tra thêm |
| **Hậu** | Hoàng hậu | Áo linen bó xếp ly, vòng cổ bản rộng (*wesekh*), mũ kền kền + hai lông vũ cao + đĩa mặt trời, hoặc mũ chóp bằng màu xanh kiểu Nefertiti; cầm **sistrum** (lục lạc thờ cúng) | Lắc sistrum → sóng sáng / lùi / quỵ gối | Sistrum dùng trong nghi lễ [có nguồn: UCL Digital Egypt]; vương miện: [cần kiểm tra thêm] |
| **Vua** | Pharaoh ra trận | **Khepresh** (vương miện xanh, đội khi ra trận) có rắn hổ mang **uraeus** trước trán; râu giả; **gậy móc và roi** (crook & flail); váy shendyt; vòng cổ wesekh; khopesh | Vung khopesh / lùi / ngã sấp | [có nguồn: Wikipedia "Regalia of the Pharaoh"] |

Chi tiết đẹp có nguồn: các tượng cung thủ Nubia trong mộ Mesehti mặc **váy đỏ có hoa văn xanh lá**, khiên và gương mặt
mỗi tượng một khác [có nguồn: egypt-museum.com]. Có thể dùng làm biến thể cho quân Tốt.

### 5.3 Màu sắc và hoa văn

- **Màu:** vàng đất sa thạch, xanh lapis lazuli, ngọc lam, vàng kim, đỏ son đất, trắng linen, đen. Có **"xanh Ai Cập"**,
  sắc tố nhân tạo cổ nhất, tương tự "tím Hán" của bộ Tần.
- **Hoa văn:** dải chữ tượng hình, hoa sen và cói giấy, cánh kền kền, bọ hung có cánh, mắt Horus, ankh.

### 5.4 Khung cảnh

- **Sảnh cột Karnak:** 134 cột sa thạch hình cây cói giấy, 12 cột giữa cao nhất, phần trên còn dấu sơn màu
  [có nguồn: Đại học Memphis, Smarthistory, Archaeology 2021].
- Hai bên là hàng cột cói giấy, nền sa thạch có dải chữ tượng hình, hai cột obelisk ở cổng.
- Nền xa: sông Nile, hàng cọ, kim tự tháp mờ trong hoàng hôn. Giữ lò lửa hiện có.
- **Tài sản CC0 dùng làm trang trí** (tượng tĩnh đặt quanh sân, không phải quân cờ): đầu tượng Amenhotep III của Cleveland
  Museum of Art (CC0, Sketchfab); tượng khổng lồ Ramesses II (CC0, Sketchfab). Đây là bản quét độ phân giải cao, phải giảm
  lưới rất mạnh. Tượng bán thân Nefertiti (Berlin) có bản quét CC, cần xem đúng giấy phép.

### 5.5 Nhạc nền

- **Nhạc Ai Cập cổ đại không còn bản ký âm nào** trước thời Hy Lạp–La Mã; mọi bản "phục dựng" đều là suy đoán
  [có nguồn: Kelsey Museum, Đại học Michigan]. Vì vậy chỉ có thể làm nhạc **lấy cảm hứng** từ nhạc cụ cổ: đàn hạc,
  đàn lyre, đàn luýt, sáo, sáo kép, sistrum, trống khung.
- Sáo kép **arghul** ngày nay trông rất giống sáo kép trong tranh Ai Cập cổ [có nguồn: UCL Digital Egypt].
- Nhạc dân gian Ai Cập được xem là gần với nhạc cổ nhất là các nghi lễ *zikr* và *zār* (ý kiến của giới nghiên cứu,
  chưa phải bằng chứng).

| Lựa chọn | Đặc điểm | Tình trạng bản quyền |
|---|---|---|
| **Giai điệu của Sayed Darwish**, ví dụ *Salma ya salama* (1919) | "Cha đẻ của nhạc Ả Rập hiện đại", rất Ai Cập, vui tươi | Mất năm 1923. Ai Cập và Việt Nam bảo hộ đời tác giả + 50 năm → đã hết. Ở Mỹ, tác phẩm xuất bản trước 1931 đã là public domain. **Bản Dalida 1977 có bản quyền riêng**, không dùng |
| **Nhịp Saidi** (Thượng Ai Cập): Dum–Tek–Dum–Dum–Tek, kèn mizmar, trống tabla | Hợp đoạn giao tranh, gắn với võ gậy *tahtib* [có nguồn: Kennedy Center] | Nhịp và thể loại dân gian không có bản quyền |
| Nhạc nền CC0 có sẵn: **"Desert Mystic (dynastic Egyptian theme)"** của PolygonDan (OpenGameArt), "Desert Loop" của iamoneabe | Cắm vào dùng ngay được | CC0 theo trang tải. Cần nghe thử chất lượng |

**Tránh:** quốc ca Ai Cập *Bilady, Bilady, Bilady* (cũng do Sayed Darwish viết). Dùng quốc ca trong game là thiếu tế nhị.
**Tránh:** "Hurrian Hymn" (bài nhạc cổ nhất thế giới). Bài này từ Ugarit (Syria), không phải Ai Cập.

---

## 6. Model "tả thực": lấy ở đâu, làm thế nào

Khối lượng: **3 bộ × 6 quân = 18 nhân vật tả thực đã rig**, cộng **động vật bốn chân** (ngựa cho Mã của cả ba bộ, voi
cho Xe Đại Việt, ngựa kéo xe cho Xe Tần và Mã Ai Cập, **nhân sư thân sư tử cho Xe Ai Cập**). Động vật bốn chân không có sẵn trong Mixamo, phải tự rig và tự
làm hoạt ảnh. Đây là phần tốn công nhất của cả tính năng.

| Nguồn | Phù hợp cho | Giấy phép | Hạn chế |
|---|---|---|---|
| **MPFB 2** (MakeHuman cho Blender) | Thân người tả thực làm nền, có rig | Phần mềm GPLv3; **asset xuất ra là CC0** (đổi từ 2020) [có nguồn: makehumancommunity.org, GitHub] | Cần Blender ≥ 4.2. Quần áo/giáp phải tự dựng; giấy phép quần áo của bên thứ ba phải kiểm tra riêng |
| **Mixamo** (Adobe) | Tự gắn xương, hoạt ảnh người (đi, đâm, trúng đòn, ngã) | Dùng miễn phí trong game thương mại, không cần ghi công; **không được phát tán file gốc đứng riêng** [nguồn: diễn đàn Adobe, chưa đọc được văn bản điều khoản gốc 2026] | Không có động vật; hoạt ảnh phải đổi tên khớp hợp đồng `idle/walk/attack/hit/die`; cần xác minh lại điều khoản trước khi phát hành |
| **AI ảnh → 3D mã nguồn mở**: TRELLIS.2 (Microsoft), TripoSR | Dựng nhanh từ concept art | **MIT** theo các bài tổng hợp, cần đọc file LICENSE gốc | Thường cần GPU NVIDIA (máy Mac chưa kiểm chứng; có thể chạy trên Hugging Face Space hoặc thuê GPU); lưới cần dựng lại topology; vũ khí cầm tay thường mất khi tạo dáng chữ T (đã gặp với v2fun) |
| Hunyuan3D 2.1 (Tencent) | Như trên, chất lượng cao | Community License: **không áp dụng ở EU, Anh, Hàn Quốc**; trên 1 triệu người dùng tháng cần giấy phép thương mại | Rủi ro pháp lý cao hơn MIT |
| Meshy, v2fun (bản miễn phí) | — | Ghi CC BY 4.0 | **Khóa tải về ở gói Free** (đã thử ngày 2026-11-14) |
| Bản quét bảo tàng (Sketchfab CC0: Ramesses II, Amenhotep III) | Tượng trang trí trong khung cảnh, tham chiếu khuôn mặt/trang phục | CC0 | Không dùng làm quân cờ được (tượng tĩnh, hàng triệu tam giác) |
| Mua asset (Fab, Sketchfab Store, CGTrader) | Rút ngắn thời gian | Theo từng sản phẩm | Chưa khảo sát giá; khó tìm đúng văn hóa và đúng thời kỳ |

**Ngân sách hiệu năng (ước tính, chưa đo):** một nhân vật tả thực khoảng 8–15 nghìn tam giác cộng một bộ texture
1024 thì sau meshopt + webp nặng khoảng **0.6–1.5 MB mỗi file**, gấp 3–7 lần hiện nay (210 KB). Hai bộ văn minh khác nhau
là 12 model trên bàn. Nên **chỉ tải bộ của hai người đang chơi**. Canvas đang giới hạn 1.5x và có kiểm tra trình kết
xuất phần mềm (`isSoftwareRenderer`), cần đo lại trên máy yếu.

**Gợi ý hướng làm (để bàn ở bước thiết kế):** thân người MPFB 2 (CC0) → dựng trang phục/giáp/vũ khí trong Blender bằng
script như quy trình hiện tại → hoạt ảnh Mixamo hoặc tự làm theo hợp đồng clip → `npm run models`. Làm thử **một quân Tốt
của một bộ** trước để đo dung lượng, chất lượng và công sức, rồi mới quyết định làm cả 18.

### 6.1 Kết quả làm thử quân Tốt Ai Cập (2026-11-30, nhánh `spike/realistic-pawn`, không merge)

Script: `apps/web/scripts/blender/spike_egypt_pawn.py` (MPFB 2.0.18 trên Blender 5.3, chạy nền, dựng xong trong ~4 giây).

| Đo | Quân Tốt chibi hiện tại (`pawn-5`) | Lính giáo tả thực (bản thử) |
|---|---|---|
| Dung lượng sau `npm run models` | 214 KB | **200 KB** |
| Tam giác | ~6.100 | ~9.000 (thân MPFB giảm lưới còn 30%) |
| Mesh (draw call) mỗi quân | 11 | **1** (một mesh, một vật liệu) |
| Texture | 512, ảnh vẽ | bảng màu 64×64 (8 ô màu phẳng, kiểu KayKit) |
| FPS, 16 quân Tốt tả thực, M1, 1440×900 | — | 60 fps, p95 17,5 ms (M1 chạm trần 60 fps nên không so được; máy yếu chưa đo) |

Kết luận:

- **Ước tính 0.6–1.5 MB/file ở trên là sai:** ở khoảng cách bàn cờ không cần texture chi tiết, màu phẳng trên bảng màu là
  đủ, nên file tả thực vẫn khoảng 200 KB.
- **Tỷ lệ người thật làm quân cờ trông nhỏ và mảnh:** ở chiều cao hiện tại (`HEIGHT.p = 0.9`, tính cả ngọn giáo) lính
  giáo mảnh hơn quân chibi rất nhiều. Tăng lên 1.25 thì đọc rõ hơn hẳn. Bộ tả thực cần **"tả thực anh hùng"**: phóng to
  cả bộ, vai và vũ khí to hơn người thật một chút, mũ/khiên tạo dáng rõ, vùng màu đội lớn (khiên + đai lưng làm được).
- **Khuôn mặt, da gần như không thấy ở góc nhìn tổng;** cảnh cận khi ăn quân thì thấy dáng người, váy, khiên.
- **Hoạt ảnh keyframe bằng script đủ dùng** (5 clip, điểm trúng đòn ở 0.6), nhưng còn cứng. Chưa cần Mixamo.
- **Chưa thử:** động vật bốn chân (nhân sư, ngựa) vì MPFB chỉ dựng người; máy yếu/điện thoại; tay chưa nắm chặt; váy
  hơi xuyên qua chân khi đi.

---

## 7. Nhạc: làm sao cho hợp pháp

### 7.1 Ba lớp bản quyền của một bản nhạc

1. **Giai điệu/tác phẩm:** dân ca khuyết danh, nhạc cổ → public domain.
2. **Bản phối:** người phối hiện đại có bản quyền với bản phối của họ.
3. **Bản thu âm:** hãng/nghệ sĩ thu có quyền riêng với bản thu.

Một bài dân ca public domain **không có nghĩa là bản thu trên YouTube dùng được**. Phải tự phối và tự thu, hoặc dùng
bản thu có giấy phép CC.

### 7.2 Thời hạn bảo hộ liên quan

- **Việt Nam:** đời tác giả + 50 năm.
- **Trung Quốc:** đời tác giả + 50 năm.
- **Ai Cập:** đời tác giả + 50 năm.
- **Mỹ (2026):** tác phẩm xuất bản trước 1931 là public domain. **Bản thu âm xuất bản năm 1925 trở về trước** là public
  domain từ ngày 2026-01-01 theo Music Modernization Act; bản thu 1926 sẽ hết hạn ngày 2027-01-01 [có nguồn: Duke Center
  for the Study of the Public Domain]. Đĩa 78 vòng rất cũ của nhạc Việt/Hoa/Ai Cập trên Internet Archive có thể dùng ở
  Mỹ, nhưng chất lượng âm thanh kém và phải kiểm tra năm xuất bản từng đĩa.

### 7.3 Ba cách sản xuất

| Cách | Mô tả | Hợp với | Ghi chú |
|---|---|---|---|
| **A. Tự phối trên GarageBand** (có sẵn trên Mac) | Phối giai điệu public domain bằng nhạc cụ ảo | Trung Hoa (có tỳ bà, nhị hồ, bộ gõ Trung Hoa và loop cổ tranh, sáo) | Apple cho dùng loop/nhạc cụ **miễn phí bản quyền để sáng tác nhạc của riêng mình**, chỉ cấm phát tán loop đứng riêng [có nguồn: Apple Support 102034]. **Không có đàn bầu, đàn tranh Việt, arghul hay mizmar** |
| **B. Thuê nghệ sĩ thu âm** | Nghệ sĩ đàn bầu/đàn tranh (Việt Nam), nghệ sĩ oud/ney (Ai Cập) thu giai điệu public domain, ký hợp đồng chuyển nhượng quyền bản thu | Đại Việt (gần như bắt buộc), Ai Cập | Có chi phí; chất lượng và độ "thật" cao nhất |
| **C. Dùng bản CC0/CC-BY có sẵn** | OpenGameArt, Freesound (lọc CC0), Silverman Sound (CC BY 4.0) | Ai Cập (Desert Mystic CC0), Trung Hoa | Nhanh nhất, nhưng không phải giai điệu "biểu tượng" và thiếu nhạc Việt |

### 7.4 Thông số kỹ thuật (giữ như hiện tại)

Mỗi nền văn minh một vòng lặp dài 2–3 phút, mp3 128 kbps stereo, khoảng 2 MB, phát qua `<audio>`. Chỉ tải bài của nền
văn minh đang chơi. Đầu và cuối vòng lặp phải nối liền (crossfade sẵn trong file). Ghi nguồn gốc giai điệu, người phối và
người thu vào `public/audio/CREDITS.md` như cách làm hiện tại.

### 7.5 Ngoại lệ: *Thịnh vượng Việt Nam sáng ngời* (nhạc Đại Việt)

Bài này còn bản quyền, nên khác ba lớp ở mục 7.1 ở chỗ **lớp 1 (tác phẩm) cũng phải xin phép**:

| Lớp | Ai giữ quyền | Cần gì |
|---|---|---|
| Tác phẩm (giai điệu) | Bùi Trường Linh, hoặc tổ chức quản lý tập thể (như VCPMC) nếu anh đã ủy quyền [chưa xác minh anh có ủy quyền không] | Giấy phép **làm bản phối không lời** (tác phẩm phái sinh) và **phát trên mạng** trong game, phát lặp vô hạn, không thời hạn hoặc thời hạn rõ ràng |
| Bản phối | Người phối | Nếu tự phối hoặc thuê phối: hợp đồng chuyển quyền bản phối cho mình |
| Bản thu | Người/hãng thu âm | Nếu dùng bản beat chính thức của tác giả: phải xin thêm quyền bản thu từ đơn vị sản xuất. Nếu tự thu: không cần |

- **Cách làm đề xuất:** liên hệ tác giả qua địa chỉ bản quyền ghi trên kênh YouTube chính thức. Xin văn bản cho phép,
  ghi rõ: tên game, site công khai, miễn phí hay có thu tiền, bản không lời, phát lặp làm nhạc nền, có ghi công. Lưu văn
  bản trong repo (hoặc nơi riêng nếu có thông tin cá nhân) và ghi vào `public/audio/CREDITS.md`.
- **Chưa có giấy phép thì không phát công khai.** Bản dựng thử nội bộ thì được, nhưng không đưa lên chess.duydq.cloud.
- **Rủi ro phụ:** nếu bài đã đăng ký Content ID trên YouTube, người chơi phát trực tiếp game có thể bị khiếu nại bản
  quyền. Nên hỏi tác giả luôn điểm này.
- **Ghi công:** bài là ca khúc yêu nước đương đại, gắn với Đại lễ 80 năm Quốc khánh. Nên ghi tên bài và tác giả trong
  phần ghi công để người chơi quốc tế biết đây là nhạc hiện đại, không phải nhạc thời Trần.

---

## 8. Câu hỏi để quyết định ở bước thiết kế

1. **Chế độ `local`** (hai người một máy, hai nền văn minh khác nhau): **đã chốt 2026-11-30: theo lượt đi.** Hai bài
   chạy song song, mỗi lần đổi lượt thì chuyển âm lượng mượt sang bài của bên đang đi, nhạc không phát lại từ đầu.
2. **Khung cảnh** khi hai bên khác nhau: **đã chốt 2026-11-30: chia đôi sân.** Mỗi nửa sân (nền, tường, đồ trang trí)
   mang văn hóa của đội quân đứng bên đó; hai bên cùng nền văn minh thì cả sân là một. Mỗi bộ phải dựng được dạng nửa sân,
   và đường nối ở hai bên trái/phải phải ghép được với mọi bộ khác.
3. **Cùng một nền văn minh:** phân biệt hai đội bằng vùng nhuộm màu đội. Màu đội có đổi theo văn hóa không (ví dụ Đại
   Việt đỏ/vàng, Ai Cập lam/đỏ)?
4. **Online:** máy chủ phải biết lựa chọn của đối thủ, tức là phải đổi `RoomState` trong `packages/shared` và giao thức.
   Đánh với máy thì máy chọn ngẫu nhiên hay theo cấp độ?
5. **Bộ hiện tại** (hiệp sĩ châu Âu trung cổ): **đã chốt 2026-11-30: giữ làm nền văn minh thứ tư, "Châu Âu trung cổ",
   và là bộ mặc định.** Sân lâu đài phải cắt được thành nửa sân. Chấp nhận lệch phong cách (chibi bên cạnh tả thực).
6. **Thứ tự làm:** **đã chốt 2026-11-30: Ai Cập là bộ tả thực đầu tiên**, quân Tốt làm thử là lính giáo Ai Cập. Sau đó
   mới đến Đại Việt và Trung Hoa. Mặc định đề xuất (chủ dự án chưa phản đối): máy chọn ngẫu nhiên một nền văn minh khác
   bộ của người chơi; online thì chọn ở sảnh, máy chủ lưu theo ghế và khóa khi ván bắt đầu; màu đội giữ đỏ/xanh cho mọi
   bộ. Việc xin phép bài *Thịnh vượng Việt Nam sáng ngời* có thể mất thời gian, nên gửi đề nghị ngay từ đầu, song song với
   việc dựng model.

---

## 9. Nguồn tham khảo

**Đại Việt**
- [Trần dynasty military tactics and organization — Wikipedia](https://en.wikipedia.org/wiki/Tr%E1%BA%A7n_dynasty_military_tactics_and_organization)
- [Mongol invasions of Vietnam — Wikipedia](https://en.wikipedia.org/wiki/Mongol_invasions_of_Vietnam)
- [Battle of Bình Lệ Nguyên — Wikipedia](https://en.wikipedia.org/wiki/Battle_of_B%C3%ACnh_L%E1%BB%87_Nguy%C3%AAn)
- [Trần Thái Tông — Wikipedia](https://en.wikipedia.org/wiki/Tr%E1%BA%A7n_Th%C3%A1i_T%C3%B4ng)
- [Tran Dynasty — Britannica](https://www.britannica.com/topic/Tran-dynasty)
- [Lính Trần thích chữ "Sát Thát" — VietJack (SBT Lịch sử 7)](https://vietjack.com/sbt-lich-su-7-cd/cau-3-trang-36-sbt-lich-su-lop-7-canh-dieu.jsp)
- [Đại Việt Cavalry (Trần dynasty) — ArtStation (tranh phục dựng, không phải tư liệu)](https://www.artstation.com/artwork/k6Vgn)
- [Ancient costumes of Vietnam — Vietnamnet (áo Cổn, mũ Miện)](https://vietnamnet.vn/en/experts-revive-traditional-costumes-on-the-screen-562482.html)
- [Dự án Việt phục của Lê Long Dũng — Tuổi Trẻ](https://tuoitre.vn/thanh-loc-mau-thuy-huong-ly-hoa-than-vua-hoang-hau-trong-du-an-viet-phuc-cua-le-long-dung-20210807125828051.htm)
- [Dáng rồng các triều đại — Tuổi Trẻ](https://tuoitre.vn/tet-giap-thin-xem-linh-vat-rong-ti-thi-to-mo-dang-rong-cac-trieu-dai-phong-kien-viet-nam-20240202005948463.htm)
- [So sánh hình tượng rồng qua các triều đại — lsvn.vn](https://lsvn.vn/so-sanh-hinh-tuong-rong-qua-cac-trieu-dai-cua-viet-nam-bieu-tuong-va-van-hoa-tuong-khac-1707710738.html)
- [Biểu tượng chim Lạc trên trống đồng Đông Sơn — Đại Đoàn Kết](https://daidoanket.vn/bieu-tuong-chim-lac-tren-trong-dong-dong-son-10260921.html)
- [Mỹ thuật Đông Sơn — Đại biểu Nhân dân](https://daibieunhandan.vn/my-thuat-dong-son-nhin-tu-trang-tri-hoa-van-va-dieu-khac-tren-do-dong-post402490.html)
- [Trang trí tượng uyên ương — Bảo tàng Lịch sử Quốc gia (PDF)](https://baotanglichsu.vn/DataFiles/2020/10/News/thong%20bao%20khoa%20hoc/Ngo%20Thi%20Lan%20-%20Trang%20tri%20tuong%20uyen%20uong.pdf)
- [Ngói lá đề trang trí rồng thời Trần, chùa Hoa Yên — UNESCO WHC](https://whc.unesco.org/en/documents/220697)
- [Chùa tháp Phổ Minh — Tiền Phong](https://tienphong.vn/ngoi-chua-thap-co-gan-800-nam-tuoi-luu-giu-bao-vat-quoc-gia-post1624943.tpo)
- [Thời Trần, dấu ấn của vương triều thượng võ — Nhân Dân](https://special.nhandan.vn/thoitrand-unvuongtrieuthuongvo/index.html)
- [Traditional Vietnamese musical instruments — Wikipedia](https://en.wikipedia.org/wiki/Traditional_Vietnamese_musical_instruments)
- [Pentatonic scale — Transparent Language Vietnamese blog](https://blogs.transparent.com/vietnamese/tag/pentatonic-scale)
- [Nhã nhạc — Wikipedia](https://en.wikipedia.org/wiki/Nh%C3%A3_nh%E1%BA%A1c)
- [Du xuân với điệu hát trống cơm — SGGP](https://www.sggp.org.vn/du-xuan-voi-dieu-hat-trong-com-post779356.html)
- [Số phận của "Trống cơm" — Lao Động](https://news.laodong.vn/van-hoa-giai-tri/so-phan-cua-trong-com-va-loat-ca-khuc-trieu-view-nhung-khong-co-tac-gia-1708573.ldo)
- [Người sáng tác… dân ca — Tuổi Trẻ](https://tuoitre.vn/nguoi-sang-tac-dan-ca-523593.htm)
- [Vietnamese Traditional Dan Bau Music — Bandcamp (all rights reserved)](https://phamducthanh.bandcamp.com/)
- [Bùi Trường Linh — Wikipedia tiếng Việt](https://vi.wikipedia.org/wiki/B%C3%B9i_Tr%C6%B0%E1%BB%9Dng_Linh)
- [Bùi Trường Linh kể chuyện sáng tác Thịnh vượng Việt Nam sáng ngời — Báo Lâm Đồng](https://baolamdong.vn/print/426400.html)
- [Thịnh vượng Việt Nam sáng ngời gây sốt — Lao Động](https://news.laodong.vn/van-hoa-giai-tri/thinh-vuong-viet-nam-sang-ngoi-cua-a-quan-bui-truong-linh-gay-sot-sau-vu-chau-dang-khoa-1693298.ldo)
- [Từ giai điệu tự hào đến niềm tin thịnh vượng — Đại biểu Nhân dân](https://daibieunhandan.vn/tu-giai-dieu-tu-hao-den-niem-tin-thinh-vuong-viet-nam-sang-ngoi-10399818.html)

**Trung Hoa**
- [Terracotta Army — Wikipedia](https://en.wikipedia.org/wiki/Terracotta_Army)
- [Kneeling archer — Met Museum](https://metmuseum.org/art/collection/search/640798)
- [Terracotta warrior types — Travel China Guide](https://www.travelchinaguide.com/attraction/shaanxi/xian/terra_cotta_army/warrior-types.htm)
- [Polychromy of the Terracotta Army — Bavarian State Office report 2005 (PDF)](https://www.arc.ed.tum.de/fileadmin/w00cgv/rkk/media_rkk/downloads/JB_2005_klein.pdf)
- [The Terracotta Warriors — Smarthistory](https://smarthistory.org/the-terracotta-warriors)
- [Chinese armour — Wikipedia](https://en.wikipedia.org/wiki/Chinese_armour)
- [Tang armour futun — Orientations](https://www.orientations.com.hk/highlights/the-religious-and-humanistic-context-of-chinese-tang-dynasty-armour-futun)
- [Color in Chinese culture — Wikipedia](https://en.wikipedia.org/wiki/Chinese_colors)
- [Mianguan — Wikipedia](https://en.wikipedia.org/wiki/Mianguan)
- [Fengguan — Wikipedia](https://en.wikipedia.org/wiki/Fengguan)
- [Ambush from Ten Sides — Wikipedia](https://en.wikipedia.org/wiki/Ambush_from_Ten_Sides)
- [Guan Pinghu — Wikipedia](https://en.wikipedia.org/wiki/Guan_Pinghu)
- [Mo Li Hua — Wikipedia](https://en.wikipedia.org/wiki/Mo_Li_Hua)
- [Royalty Free Chinese Music (CC BY 4.0) — Silverman Sound](https://www.silvermansound.com/royalty-free-chinese-music)
- [Apple Celebrates Chinese Music with GarageBand Update — Apple Newsroom](https://www.apple.com/newsroom/2016/05/17Apple-Celebrates-Chinese-Music-with-GarageBand-Update/)

**Ai Cập**
- [Mesehti — Wikipedia](https://en.wikipedia.org/wiki/Mesehti)
- [Sphinx of Hatshepsut (granite, có sơn, khăn nemes) — Met 31.3.166](https://artistproject.metmuseum.org/toah/works-of-art/31.3.166)
- [Head and Shoulders of a Sphinx of Hatshepsut (râu sơn xanh, nemes vàng) — Met](https://www.metmuseum.org/art/collection/search/549029)
- [Model of Nubian Archers — egypt-museum.com](https://egypt-museum.com/model-of-nubian-archers/)
- [Global Egyptian Museum — mô hình lính Mesehti](https://www.globalegyptianmuseum.org/record.aspx?id=15304)
- [Khopesh — Wikipedia](https://en.wikipedia.org/wiki/Khopesh)
- [Weapons in Ancient Egypt — World History Encyclopedia](https://www.worldhistory.org/article/1035/weapons-in-ancient-egypt)
- [Regalia of the Pharaoh — Wikipedia](https://en.wikipedia.org/wiki/Regalia_of_the_Pharaoh)
- [Musical instruments — UCL Digital Egypt](https://www.ucl.ac.uk/museums-static/digitalegypt//furniture/musicinstruments.html)
- [Music in Ancient Egypt — Kelsey Museum, University of Michigan](https://exhibitions.kelsey.lsa.umich.edu/galleries/Exhibits/MIRE/Introduction/AncientEgypt/AncientEgypt.html)
- [Great Hypostyle Hall — University of Memphis](https://www.memphis.edu/hypostyle/tour_hall/great_columns.php)
- [Temple of Amun-Re and the Hypostyle Hall — Smarthistory](https://smarthistory.org/temple-of-amun-re-and-the-hypostyle-hall-karnak)
- [Karnak columns cleaned — Archaeology 2021](https://archaeology.org/news/2021/08/10/210811-karnak-columns-cleaned)
- [Salma Ya Salama — Wikipedia](https://en.wikipedia.org/wiki/Salma_Ya_Salama)
- [Sayed Darwish — Wikipedia](https://en.wikipedia.org/wiki/Sayed_Darwish)
- [Saidi rhythms with Karim Nagi — Kennedy Center](https://www.kennedy-center.org/education/resources-for-educators/classroom-resources/lessons-and-activities/activities/tap/karim-nagi-saidi-rhythms/)
- [Desert Mystic (dynastic Egyptian theme) CC0 — OpenGameArt](https://opengameart.org/content/desertmystic-dynastic-egyptian-theme-cc0)
- [Desert Loop CC0 — OpenGameArt](https://opengameart.org/content/desert-loop)
- [Head of Amenhotep III, CC0 — Sketchfab (Cleveland Museum of Art)](https://sketchfab.com/3d-models/1952513-head-of-amenhotep-iii-ff3dd192a81944a0a93a54beb8a7a27f)
- [Colossal sculpture of Ramesses II, CC0 — Sketchfab](https://www.sketchfab.com/3d-models/colossal-sculpture-of-ramesses-ii-4fdb2b2cb9e14f12ac7c11f385ce0104)
- [Nefertiti bust 3D scan released — Smithsonian Magazine](https://www.smithsonianmag.com/smart-news/3-d-scans-bust-nefertiti-are-now-available-online-180973628/)

**Model, nhạc, bản quyền**
- [MakeHuman license](https://static.makehumancommunity.org/about/license.html) · [MPFB 2 — GitHub](https://github.com/makehumancommunity/mpfb2) · [MPFB — Blender Extensions](https://extensions.blender.org/add-ons/mpfb/)
- [Mixamo FAQ: licensing, royalties, ownership — Adobe Community](https://community.adobe.com/t5/mixamo-discussions/mixamo-faq-licensing-royalties-ownership-eula-and-tos/td-p/13234775)
- [Best free open-source image-to-3D models 2026 (TRELLIS 2, Hunyuan3D)](https://aitoolsdirectory.si/blog/best-free-open-source-image-to-3d-ai-models-2026)
- [Using royalty-free loops in GarageBand with commercial work — Apple Support](https://support.apple.com/en-us/102034)
- [Freesound — Wikipedia (giấy phép CC0/CC BY/CC BY-NC)](https://en.wikipedia.org/wiki/Freesound)
- [Pianobook FAQ](https://www.pianobook.co.uk/faq/)
- [Public Domain Day 2026 — Duke CSPD](https://web.law.duke.edu/cspd/publicdomainday/2026/)
- [Public domain in the United States — Wikipedia](https://en.wikipedia.org/wiki/Public_domain_in_the_United_States)
