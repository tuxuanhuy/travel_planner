# Thông báo dữ liệu và phần mềm bên thứ ba

Giấy phép MIT trong [`LICENSE`](./LICENSE) chỉ áp dụng cho mã nguồn do dự án
viết. Các bộ dữ liệu, thư viện và dịch vụ bên ngoài dưới đây có điều khoản
riêng; không gộp chúng vào giấy phép MIT.

## Dữ liệu được đóng gói

### GeoNames — CC BY 4.0

`data/cities.json.gz` được tạo từ bộ trích xuất GeoNames `cities500`, có lọc
và chuyển đổi định dạng.

- Nguồn: <https://www.geonames.org/>
- Giấy phép: [Creative Commons Attribution 4.0 International](https://creativecommons.org/licenses/by/4.0/)
- Văn bản giấy phép đầy đủ: [`licenses/CC-BY-4.0.txt`](./licenses/CC-BY-4.0.txt)
- Ghi công: “Contains data from GeoNames (https://www.geonames.org/), licensed
  under CC BY 4.0. The data has been filtered and reformatted.”

### OpenStreetMap — ODbL 1.0

`data/railway-stations.json.gz` và `data/railway-routes.json.gz` là các trích
xuất đường sắt đã xử lý từ OpenStreetMap. Các cơ sở dữ liệu phái sinh này được
cung cấp theo ODbL 1.0.

- Nguồn và ghi công: © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright)
- Giấy phép: [Open Database License 1.0](https://opendatacommons.org/licenses/odbl/1-0/)
- Văn bản giấy phép đầy đủ: [`licenses/ODbL-1.0.txt`](./licenses/ODbL-1.0.txt)
- Dữ liệu máy đọc được được phân phối trong thư mục [`data/`](./data/).

Khi phân phối hoặc sử dụng công khai cơ sở dữ liệu đường sắt phái sinh, hãy
tuân thủ các điều khoản ghi công, chia sẻ tương tự và cung cấp dữ liệu theo
ODbL. Việc mã nguồn ứng dụng được cấp phép MIT không thay đổi giấy phép của
các bộ dữ liệu này.

### OurAirports — Public Domain

`data/airports.json.gz` được lọc và chuyển đổi từ tệp sân bay của OurAirports.
Điều khoản nguồn ghi: “All data is released to the Public Domain, and comes
with no guarantee of accuracy or fitness for use.” Không có văn bản giấy phép
riêng nào được OurAirports công bố cho bộ dữ liệu này.

- Nguồn và điều khoản: <https://ourairports.com/data/>
- Ghi công được khuyến khích nhưng không bắt buộc theo trang điều khoản nguồn.

## Phần mềm và dịch vụ

### Leaflet 1.9.4 — BSD 2-Clause

Leaflet được đóng gói trong [`vendor/leaflet/`](./vendor/leaflet/). Văn bản
BSD 2-Clause đầy đủ, bao gồm thông báo bản quyền và tuyên bố miễn trừ trách
nhiệm, nằm tại [`vendor/leaflet/LICENSE`](./vendor/leaflet/LICENSE).

### OpenStreetMap tiles và Nominatim

Bản đồ nền sử dụng tile trực tuyến có ghi công OpenStreetMap; tìm kiếm trực
tuyến tùy chọn gửi truy vấn tới Nominatim sau khi người dùng bấm nút tìm.
OpenStreetMap data được cấp phép ODbL; dịch vụ tile và Nominatim còn có chính
sách sử dụng riêng:

- [OpenStreetMap copyright and attribution](https://www.openstreetmap.org/copyright)
- [Tile usage policy](https://operations.osmfoundation.org/policies/tiles/)
- [Nominatim usage policy](https://operations.osmfoundation.org/policies/nominatim/)

Các dịch vụ này không được đóng gói trong mã nguồn; việc sử dụng phải tuân
theo chính sách hiện hành của nhà cung cấp.

