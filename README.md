# World Route Planner

Ứng dụng web tĩnh giúp lập và so sánh hành trình nhiều điểm, tra cứu thành
phố, sân bay, nhà ga và tuyến đường sắt. Ứng dụng có thể tìm kiếm các bộ dữ
liệu đã tải về khi ngoại tuyến; tìm kiếm trực tuyến là tùy chọn.

## Sử dụng

Mở [ứng dụng trên GitHub Pages](https://tuxuanhuy.github.io/travel_planner/),
hoặc chạy máy chủ HTTP cục bộ từ thư mục dự án:

```powershell
python -m http.server 8000
```

Sau đó mở <http://localhost:8000/>. Không mở `main.html` bằng giao thức
`file://`: trình duyệt cần HTTP để tải dữ liệu gzip và đăng ký service worker.

Khi có mạng, ứng dụng tải và lưu các tệp dữ liệu gzip để tìm kiếm ngoại tuyến
ở những lần mở sau. Sau lần đầu mở ứng dụng, hãy tải lại trang khi vẫn có mạng
để chắc chắn service worker đã kiểm soát trang và lưu các bộ dữ liệu. Tìm kiếm
ngoại tuyến vẫn hoạt động khi không có mạng; bản đồ nền OpenStreetMap và tìm
kiếm Nominatim trực tuyến thì cần kết nối internet.

## Bộ dữ liệu

Các số liệu dưới đây là của snapshot được ghi trong
[`data/metadata.json`](./data/metadata.json); dữ liệu có thể cũ hoặc không đầy
đủ như mô tả trong [ghi chú dữ liệu](./data/README.md).

| Nội dung | Số bản ghi | Nguồn |
| --- | ---: | --- |
| Thành phố và địa danh | 238.200 | GeoNames `cities500` |
| Sân bay | 48.085 | OurAirports |
| Ga và điểm dừng đường sắt | 449.182 | OpenStreetMap |
| Tuyến đường sắt | 29.191 | OpenStreetMap |

Các tệp `.json.gz` được phục vụ cùng origin với ứng dụng, giải nén và phân tích
theo lô trong lúc tải. Ứng dụng không ghi thêm bản JSON đã giải nén vào bộ nhớ
lưu trữ lâu dài; các chỉ mục tìm kiếm chỉ nằm trong RAM khi trang đang mở.

## Tạo lại dữ liệu

Yêu cầu Python 3 và kết nối internet:

```powershell
python scripts\build_datasets.py
```

Script chỉ dùng thư viện chuẩn Python và tải nguồn từ GeoNames, OurAirports và
Overpass API của OpenStreetMap. Hãy tuân thủ giấy phép, chính sách sử dụng và
giới hạn truy cập của từng nguồn khi tạo lại dữ liệu.

## Triển khai

Dự án không cần bước build front-end. Workflow
[`deploy-pages.yml`](./.github/workflows/deploy-pages.yml) kiểm tra các bộ dữ
liệu trước khi triển khai GitHub Pages mỗi khi có push lên nhánh `main`.

## Giấy phép và ghi công

Giấy phép [MIT](./LICENSE) áp dụng cho mã nguồn do dự án viết, không thay thế
giấy phép riêng của dữ liệu hoặc phần mềm bên thứ ba. Xem
[`THIRD_PARTY_NOTICES.md`](./THIRD_PARTY_NOTICES.md) để biết nguồn, yêu cầu ghi
công và vị trí văn bản đầy đủ của từng giấy phép.

