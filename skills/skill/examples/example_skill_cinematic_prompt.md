# 🎬 VÍ DỤ MẪU 1: GIẢI PHẪU KỸ NĂNG `cinematic-video-prompt`

> **Tài liệu ví dụ:** `examples/example_skill_cinematic_prompt.md`  
> **Phân loại kiến trúc:** Khía cạnh 2 thuần giao tiếp (`cc.aspects: "2"`, chuẩn Progressive Disclosure v5.0)  

---

## 1. BỐI CẢNH & VẤN ĐỀ BAN ĐẦU
- **Vấn đề:** Khi yêu cầu AI sinh video (Veo 3, Kling, Sora, Runway), người dùng thường prompt mơ hồ: *"make a nice cinematic video"*. Kết quả là video bị trôi mặt, camera giật cục, ánh sáng lệch pha.
- **Dữ liệu thô:** Một từ điển hơn 700 thuật ngữ điện ảnh tiếng Anh và 11 bài học thực nghiệm rút ra từ 1,100 mẫu video.

---

## 2. QUYẾT ĐỊNH CỦA ARCHITECT (CHẨN ĐOÁN 6 KHÍA CẠNH)
- **Câu hỏi:** Có nên viết thành một Python Workflow hay một Autonomous Agent riêng không?
- **Phán quyết:** **KHÔNG**. 
  - Đây là bài toán cung cấp **từ điển quang học chuyên sâu** và **công thức ghép chuỗi** khi người dùng cần viết prompt. 
  - Mô hình tối ưu là **SKILL**. Khi Agent viết prompt video, nó chỉ cần mở cuốn sổ tay này ra tra từ khóa.

---

## 3. CƠ CẤU GIẢI PHẪU THÀNH PHẨM

```text
cinematic-video-prompt/
├── SKILL.md                                 # Master Runbook (266 dòng)
│   ├── YAML Frontmatter                     # name, description S.T.N. & cc.aspects: "2"
│   ├── Công thức tuyến tính 9 khối          # [Shot] + [Subject] + [Action] + ...
│   ├── Bảng từ khóa rút gọn                 # 10 bảng tra cứu nhanh
│   └── ## Gotchas (11 bẫy lỗi cần tránh)    # Rào chắn an toàn
│
├── references/                              # Tri thức sâu (Tách riêng để chống Context Bloat)
│   ├── 01-camera-angles-and-movement.md     # 70+ góc máy, 60+ chuyển động
│   ├── 02-lighting.md                       # 80+ thuật ngữ ánh sáng
│   ├── 03-composition.md                    # 80+ quy tắc bố cục
│   ├── 04-lens-technical-film.md            # Tiêu cự, ống kính, chất phim
│   ├── 05-style-color-mood.md               # Phong cách & phân màu
│   └── 06-materials-weather-pose.md         # Khí tượng, bề mặt, dáng điệu
│
└── subskills/                               # Kỹ năng phụ mở rộng (tối đa 1 cấp)
    ├── character-sheet-lite/                # Giữ nhất quán khuôn mặt (3 góc + 1 cận)
    └── oriental-scene-lite/                 # Bối cảnh tiên hiệp phương Đông
```

---

## 4. BÀI HỌC KINH NGHIỆM CHO CÁC SKILL KHÁC
1. Giữ `SKILL.md` dưới 300 dòng, chỉ giữ bảng tóm tắt và công thức.
2. Tách toàn bộ danh sách chi tiết (700 từ) ra `references/`.
3. Tách các bài toán con (ví dụ: giữ mặt nhân vật) vào **`subskills/`** (tối đa `1` cấp) để không làm phình `SKILL.md` gốc.
