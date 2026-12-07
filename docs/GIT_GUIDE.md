# Đưa dự án Tung lên GitHub — Windows + VS Code

Bạn đã có Git và tài khoản GitHub. Bản starter chuẩn bị code/tài liệu, **chưa tạo remote,
commit hoặc branch trên tài khoản của bạn**. ZIP không chứa Git database; làm các bước
dưới trên máy bạn. Không cần nạp bo hoặc thu dữ liệu mới chỉ để đưa code lên Git.

## 1. Mở đúng thư mục

Giải nén ZIP vào thư mục riêng, ví dụ `D:\Projects\tung-bmi270`.
Mở thư mục có `README.md`, `AGENTS.md`, `platformio.ini` bằng VS Code.
Chọn Terminal → New Terminal. Kiểm Git:

```powershell
git --version
```

Nếu không tìm được Git, mở lại VS Code sau khi cài. Link chính thức:
https://git-scm.com/install/windows

## 2. Khởi tạo và lưu mốc đầu

```powershell
git init -b main
git config --get user.name
git config --get user.email
```

Hai lệnh config chỉ xem thông tin commit hiện hành. Nếu đã đúng thì giữ nguyên.
Nếu chưa có, thay hai placeholder dưới bằng tên hiển thị bạn muốn và email commit của bạn:

```powershell
git config user.name "TEN_HIEN_THI_CUA_BAN"
git config user.email "EMAIL_COMMIT_CUA_BAN"
```

Để không công khai email cá nhân trong commit, có thể dùng địa chỉ `noreply` mà GitHub
cung cấp trong Settings → Emails. Sao chép đúng giá trị của tài khoản, không tự đoán.
Tên hiển thị Git không bắt buộc giống username GitHub; config không có --global chỉ áp
dụng repo này.

Tiếp theo:

```powershell
git add .
git status --short
```

Bạn sẽ thấy code/docs/tests được đưa vào staging. `.gitignore` đã loại `data/` (trừ README),
rawserial, `.pio`, cache và demo output. Kiểm danh sách rồi lưu mốc:

```powershell
git commit -m "chore: import B4.4 V2 baseline and project handoff"
git status
```

Mong muốn: `On branch main`, `nothing to commit, working tree clean`.
Đây là commit nhập bản V2 hiện có, không có nghĩa mọi hạng mục trong đồ án đã đạt.

## 3. Tạo repo GitHub trống

Trên GitHub, chọn **New repository**:

- Repository name: `tung-bmi270` (hoặc tên bạn chọn).
- Chọn **Private** cho đồ án đang phát triển, nếu chưa muốn công khai.
- Để repo **trống**: chưa thêm README, .gitignore hoặc license qua giao diện vì bản local
  đã có README/.gitignore và giấy phép thư viện Bosch.
- Chọn **Create repository**, sao chép HTTPS URL trong Quick Setup.

Quay lại terminal. Thay URL ví dụ bằng URL repo vừa tạo của bạn:

```powershell
git remote add origin https://github.com/TEN_GITHUB_CUA_BAN/tung-bmi270.git
git remote -v
git push -u origin main
```

Hoàn tất đăng nhập theo cửa sổ Git/GitHub trên máy nếu được yêu cầu.
Sau push thành công, tải lại trang repo: phải thấy README, AGENTS, src, include, lib, docs và tests.
Nếu báo `remote origin already exists`, hoặc `rejected/non-fast-forward`, dừng và gửi
nguyên thông báo để xử lý đúng repo; không dùng force push để vượt lỗi.

## 4. Tạo nhánh cho phần việc kế tiếp

Bước kế thật của dự án là B4.5 kiểm recovery, nên dùng:

```powershell
git switch -c feat/b4-5-recovery
git push -u origin feat/b4-5-recovery
git branch
```

Mong muốn dấu `*` ở `feat/b4-5-recovery`. Nhánh lúc mới tạo có thể giống hệt main;
chỉ sau chỉnh sửa/commit nó mới có thay đổi riêng.
Chưa tạo code SPI giả trên nhánh này. Khi bắt đầu SPI dùng nhánh riêng như `feat/spi-8nodes`.

## 5. Sau mỗi phần việc

1. Sửa code trên nhánh tương ứng và kiểm phù hợp.
2. Ghi bằng chứng mới vào docs/TEST_LOG.md; cập nhật docs/STATUS.md và KNOWN_ISSUES nếu cần.
3. Kiểm thay đổi, commit rồi push:

```powershell
git status
git diff
git add .
git commit -m "feat: add recovery test workflow"
git push
```

Thông điệp commit trên chỉ là ví dụ, phải đổi cho đúng thứ thực sự đã làm.
Không commit chữ PASS cho một bài phần cứng mới chỉ chạy mocks.

Khi phần việc đủ điều kiện, tạo Pull Request trên GitHub từ nhánh đó vào main để xem lại
diff, kết quả và merge. Không cần merge khi chỉ mới tạo nhánh hoặc chưa có kết quả đo.

Nếu đã merge trên GitHub, cập nhật main local trước khi tạo nhánh mới:

```powershell
git switch main
git pull
```

## 6. Đưa ngữ cảnh cho agent

Nếu repo private, agent cần kết nối/quyền truy cập GitHub tương ứng; link không tự cấp quyền.
Một prompt ngắn có thể dùng:

> Đọc repo Tung, bắt đầu AGENTS.md rồi docs/STATUS.md, KNOWN_ISSUES.md và TEST_LOG.md.
> Dùng nhánh hiện tại, kiểm bằng chứng trước khi yêu cầu đo lại. Một node I²C V2 đã có
> phiên crc_i2c_02 kiểm độc lập; 8 SPI vẫn đang chờ. Nhiệm vụ lần này: [ghi việc cần làm].

Trong cuộc chat hiện tại, kết nối GitHub là tùy chọn giúp đọc repo/nhánh về sau;
việc tự push bằng Git trên máy không phụ thuộc kết nối đó.

## Nguồn lệnh/thao tác

- GitHub: https://docs.github.com/en/migrations/importing-source-code/using-the-command-line-to-import-source-code/adding-locally-hosted-code-to-github
- Git name: https://docs.github.com/en/get-started/git-basics/setting-your-username-in-git
- Commit email: https://docs.github.com/en/account-and-profile/how-tos/email-preferences/setting-your-commit-email-address

Tên nhánh, thông điệp commit và tổ chức tài liệu trong hướng dẫn là quy ước đề xuất cho dự án,
không phải yêu cầu tên nhánh bắt buộc của Git.
