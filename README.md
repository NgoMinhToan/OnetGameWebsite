# Nối Thú – website

Trang giới thiệu game **Nối Thú** và chính sách bảo mật, phục vụ tại https://onetgame.minhtoan.dev (`/policy`).

- `site/`: tài nguyên tĩnh dùng chung (`style.css`, `img/`, `fonts/` Baloo 2 OFL, `app-ads.txt`).
- `src/index.html`, `src/page.html`: khuôn trang chủ và trang chính sách/404, chữ dạng `{{khoá}}`.
- `src/strings/<mã>.json`: chữ của 72 ngôn ngữ (đủ các ngôn ngữ Google Play). `vi.json` chỉ có trang chủ; chính sách tiếng Việt viết tay ở `src/policy/vi.html` và là **bản chính thức**, bản dịch khác sinh từ các khoá `p_*`.
- `tools/build.py`: sinh `dist/<mã>/{index,policy,404}.html` + `dist-conf/lang-map.conf` (bảng chọn ngôn ngữ cho nginx). Chạy `python3 tools/build.py`; thiếu khoá thì lấy tiếng Anh và in cảnh báo. Thêm ngôn ngữ: thêm dòng vào `LANGS` và một file JSON.
- `nginx.conf`: `/` và `/policy` (`/privacy`) tự chọn ngôn ngữ theo cookie `lang` (nút chọn ngôn ngữ đặt cookie) rồi theo `Accept-Language` của máy, mặc định tiếng Anh; ngôn ngữ cụ thể ở `/<mã>/`. Tiếng Ả Rập, Do Thái, Ba Tư, Urdu hiển thị phải sang trái.
- `Dockerfile`: bước Python chạy `tools/build.py`, rồi nginx alpine phục vụ `dist/`.
- `compose.yaml`: stack Dockhand `onetgame-website`, build từ repo, nối mạng `nginxproxymanager`, cổng host **3132** → 80.

## Deploy

Repo phải để **công khai**: Dockhand clone không cần thông tin đăng nhập.

Dockhand (Production) có git stack `onetgame-website` theo dõi nhánh `main` của repo này. Mỗi lần có commit mới trên `main`, Dockhand kéo code, build image và chạy lại (`docker compose up -d --build`).

Chạy thử tại máy:

```sh
docker build -t onetgame-website . && docker run --rm -p 8080:80 onetgame-website
```
