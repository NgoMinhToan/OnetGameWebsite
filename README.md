# Nối Thú – website

Trang giới thiệu game **Nối Thú** và chính sách bảo mật, phục vụ tại https://onetgame.minhtoan.dev (`/policy`).

- `site/`: HTML/CSS tĩnh (`index.html`, `policy.html`, `404.html`, `img/`, `fonts/` Baloo 2 OFL). Hình thú, nền, logo, icon lấy từ `assets/images` của repo OnetGame.
- `tools/build_index.py`: sinh `site/index.html` từ `tools/index.tpl.html` (chèn hàng thú chạy). Sửa trang chủ thì sửa file tpl rồi chạy `python3 tools/build_index.py`.
- `nginx.conf`: `/policy`, `/privacy` → `policy.html`; `/healthz` cho healthcheck.
- `Dockerfile`: nginx alpine phục vụ thư mục `site/`.
- `compose.yaml`: stack Dockhand `onetgame-website`, build từ repo, nối mạng `nginxproxymanager`, cổng host **3132** → 80.

## Deploy

Dockhand (Production) có git stack `onetgame-website` theo dõi nhánh `main` của repo này. Mỗi lần có commit mới trên `main`, Dockhand kéo code, build image và chạy lại (`docker compose up -d --build`).

Chạy thử tại máy:

```sh
docker build -t onetgame-website . && docker run --rm -p 8080:80 onetgame-website
```
