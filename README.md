![三個手機版網頁怎麼變成一個 iPhone app](docs/how_it_fits.svg)

# booking_toolbox

訂票訂位：一個 iPhone app，把三個小工具放在同一個入口。打開 app，點一個工具，選好條件，拿一張小抄，再打開訂票或訂位的網頁。

An iPhone app that puts three small booking helpers behind one icon. It is open source and you install it on your own iPhone with Xcode.

> app 只顯示小抄和打開網頁，不控制網頁。填資料、完成驗證、按送出都由你本人做。app 不繞過驗證，不會反覆重試搶票，也不問、不存姓名、電話和身分證字號。

| 工具 | 做什麼 | 原本的 repo |
| --- | --- | --- |
| 訂餐廳 | 選餐廳、人數、日期和時間。拿小抄，打開訂位頁，或直接撥電話。 | [book_restaurant](https://github.com/Ga1ou/book_restaurant) |
| 台鐵訂票 | 選車站、星期和時段。算出現在訂得到的最晚一天，再打開台鐵訂票頁。 | [get_train_ticket](https://github.com/Ga1ou/get_train_ticket) |
| 高鐵訂票 | 選車站、日期、時間和張數。拿小抄，再打開高鐵訂票頁。 | [hsr_ticket](https://github.com/Ga1ou/hsr_ticket) |

不想裝 app 的話，三個工具都有手機版網頁，用瀏覽器打開就能用：[訂餐廳](https://ga1ou.github.io/book_restaurant/)、[台鐵](https://ga1ou.github.io/get_train_ticket/)、[高鐵](https://ga1ou.github.io/hsr_ticket/)。app 裡面放的就是這三個網頁。

<p>
  <img src="docs/screens/1-home.png" width="31%" alt="app 的首頁，列出訂餐廳、台鐵訂票、高鐵訂票三個工具">
  <img src="docs/screens/2-restaurant.png" width="31%" alt="點進訂餐廳：選餐廳、人數、日期和時間">
  <img src="docs/screens/2-restaurant-sheet.png" width="31%" alt="按下一步後的訂位小抄，最下面是打開訂位頁的按鈕">
</p>

左到右：首頁、點進「訂餐廳」、按「下一步」後的小抄。這三張是 GitHub 的雲端 Mac 在 iPhone 模擬器上自動拍的，不是手繪的示意圖。台鐵和高鐵的畫面在 [docs/screens](docs/screens)。

## 這個 app 和手機版網頁差在哪

| | 手機版網頁 | 這個 app |
| --- | --- | --- |
| 怎麼打開 | 瀏覽器輸入網址，或加到主畫面 | 點主畫面上的「訂票訂位」 |
| 入口 | 三個網址 | 一個圖示，裡面三個工具 |
| 要不要網路 | 第一次要連網把網頁抓下來 | 工具本身不用連網，網頁放在 app 裡 |
| 訂票、訂位的網站 | 開在瀏覽器的新分頁 | 交給 Safari 打開 |
| 怎麼安裝 | 不用安裝 | 要用 Mac 的 Xcode 裝，見下面 |

## 裝到自己的 iPhone

這個 app 沒有上架 App Store。要自己用 Mac 把它裝進 iPhone。用免費的 Apple 帳號就可以，不用付錢。

### 要準備的東西

| 東西 | 說明 |
| --- | --- |
| 一台 Mac | 要裝 Xcode。Xcode 是 Apple 做 app 用的程式，在 Mac 的 App Store 免費下載。檔案很大，請在 Wi-Fi 下先下載好。 |
| iPhone | iOS 16 以上。 |
| 傳輸線 | 把 iPhone 接到 Mac。 |
| Apple 帳號 | 就是你 iPhone 上登入的那一個。 |

### 步驟

下面的選單名稱是照 Apple 的英文文件寫的。Xcode 每個版本的畫面會有一點不同，找名字最接近的那一個。

| 步驟 | 在哪裡做 | 做什麼 |
| :-: | --- | --- |
| 1 | Mac 的瀏覽器 | 打開這個 repo 的網頁，按綠色的 **Code**，選 **Download ZIP**。下載後點兩下解壓縮。 |
| 2 | Mac | 在解開的資料夾裡，點兩下 `BookingToolbox.xcodeproj`。Xcode 會打開這個專案。 |
| 3 | Xcode | 登入 Apple 帳號：上方選單 **Xcode → Settings → Apple Accounts**（舊版叫 Accounts），按左下角的 **+**，登入。 |
| 4 | Xcode | 選 Team（告訴 Xcode 用誰的帳號簽這個 app）：左邊欄最上面點藍色的 **BookingToolbox**，中間 TARGETS 底下點 **BookingToolbox**，上面點 **Signing & Capabilities**。勾 **Automatically manage signing**，**Team** 選「你的名字 (Personal Team)」。 |
| 5 | iPhone 和 Mac | 用線把 iPhone 接上 Mac。iPhone 問「要信任這部電腦嗎」，按信任，輸入手機密碼。 |
| 6 | Xcode | 視窗最上面中間有一個選裝置的選單，選你的 iPhone。 |
| 7 | iPhone | 第一次要打開「開發者模式」：**設定 → 隱私權與安全性 → 開發者模式**，打開，照指示重新開機。開機後按開啟，輸入手機密碼。這個選項要先做過第 5、6 步才會出現。 |
| 8 | Xcode | 按左上角的 **▶**（Run）。第一次要等一兩分鐘。完成後 app 會在 iPhone 上自己打開。 |
| 9 | iPhone | 如果 iPhone 說「未受信任的開發者」：**設定 → 一般 → VPN 與裝置管理**，點你的 Apple 帳號，按信任。再點一次 app。 |

裝好之後可以拔掉傳輸線，app 會留在 iPhone 上。

Apple 的說明（英文）：[在裝置上執行 app](https://developer.apple.com/documentation/xcode/running-your-app-on-simulated-or-physical-devices)、[打開開發者模式](https://developer.apple.com/documentation/xcode/enabling-developer-mode-on-a-device)。

### 免費帳號的限制

這些是 Apple 的規定，寫在 [Developer account overview](https://developer.apple.com/help/account/basics/about-your-developer-account)（2026-12-31 查的）：

| 規定 | 意思 |
| --- | --- |
| 7 天到期 | 裝好 7 天後，app 會打不開。把 iPhone 接回 Mac，在 Xcode 再按一次 **▶** 就能再用 7 天。 |
| 一支 iPhone 最多 3 個 | 用免費帳號自己裝的 app，一支手機最多 3 個。這個 app 把三個工具包成一個，只占一個名額。 |
| 最多 3 支裝置 | 一個免費帳號最多登記 3 支裝置。 |

### 卡住的時候

| 看到什麼 | 怎麼辦 |
| --- | --- |
| Xcode 說 bundle identifier 不能用 | 這個名字要全世界唯一。在第 4 步的畫面把 **Bundle Identifier** 後面加幾個字，例如改成 `io.github.ga1ou.BookingToolbox.sun`。 |
| Xcode 的裝置選單裡沒有你的 iPhone | 確認線有接好、iPhone 有解鎖、有按過「信任」。iPhone 的 iOS 比 Xcode 新的時候，要先更新 Xcode。 |
| iPhone 的設定裡找不到「開發者模式」 | 先做第 5、6 步。Apple 的文件說這個選項要接過 Mac 之後才會出現。 |
| Xcode 出現黃色的警告，例如 Update to recommended settings | 可以不管。紅色的才是錯誤。 |
| 7 天後 app 點了打不開 | 見上面「7 天到期」。 |

## 架構

```
booking_toolbox/
├─ BookingToolbox.xcodeproj      Xcode 專案，點兩下用 Xcode 打開
├─ BookingToolbox/               app 本身
│  ├─ BookingToolboxApp.swift    app 從這裡開始
│  ├─ HomeView.swift             首頁：工具清單
│  ├─ ToolPage.swift             一個工具的畫面：顯示放在 app 裡的網頁
│  ├─ LinkPolicy.swift           連結的規則：哪些留在 app、哪些交給 Safari、哪些不開
│  ├─ Tool.swift                 讀 Tools.json
│  ├─ Palette.swift              顏色，和三個網頁一樣
│  ├─ Tools.json                 工具清單：名稱、說明、網頁從哪個 repo 來
│  ├─ Assets.xcassets            app 圖示
│  └─ Web/                       三個手機版網頁的複本，不要手動改
├─ BookingToolboxTests/          測試：工具清單、連結的規則
├─ BookingToolboxUITests/        測試：在模擬器上打開 app、點每個工具
├─ tools/
│  ├─ sync_web.py                把三個 repo 的手機版網頁抄進 Web/
│  ├─ make_icon.py               畫 app 圖示
│  └─ pick_simulator.py          自動測試用：選一台 iPhone 模擬器
└─ tests/test_bundle.py          不用 Mac 就能跑的檢查
```

### 連結的規則

網頁在 app 裡只能讀自己資料夾的檔案。它想打開別的東西時，app 照這張表決定：

| 連結 | app 怎麼做 |
| --- | --- |
| 這個工具自己的檔案 | 在 app 裡顯示 |
| `https://` 開頭的網址（訂票頁、訂位頁、地圖、LINE） | 交給系統，用 Safari 或對應的 app 打開 |
| `tel:` 開頭的電話 | 交給系統，iPhone 會先問你要不要撥 |
| 其他（別的工具的檔案、`http://`、其他種類） | 不開 |

## 工具的網頁更新之後

三個工具各自在自己的 repo 修改。改完之後，在這個 repo 把新的網頁抄進來。三個 repo 的資料夾要和這個 repo 放在同一層。

```
python tools/sync_web.py
```

它會照 `Tools.json` 把每個 repo 最後一次 commit 的 `docs/` 抄進 `BookingToolbox/Web/`，並在 `Web/SOURCES.json` 記下是哪個 commit、每個檔案的檢查碼。之後在 Mac 重新按一次 **▶**，iPhone 上的 app 就是新的。

只想看複本是不是最新的：

```
python tools/sync_web.py --check
```

### 加一個新工具

1. 新工具要先有一個手機版網頁，放在它自己 repo 的 `docs/`，裡面有 `index.html` 和 `icon-180.png`。
2. 在 `BookingToolbox/Tools.json` 加一筆：`folder`（app 裡的資料夾名）、`repository`（repo 名）、`title`、`subtitle`。
3. 跑 `python tools/sync_web.py`。
4. `tests/test_bundle.py` 和兩個 Swift 測試裡寫著三個工具的名單，一起加上新的。

不用改 Xcode 專案檔，`Web/` 整個資料夾都會放進 app。

## 測試

不用 Mac 就能跑的（Windows 也可以）：

```
python -m unittest discover -s tests -v
```

它檢查：工具清單、抄進來的網頁沒有被手動改過也沒有少檔案、網頁只讀自己的檔案、Xcode 專案檔認得每一個 Swift 檔、專案檔裡沒有寫進任何人的 Team、app 圖示的尺寸。

要 Mac 才能跑的，交給 GitHub：每次 push，`.github/workflows/ios.yml` 會在 GitHub 的 Mac 上編譯 app，在 iPhone 模擬器（電腦裡模擬的 iPhone）上跑兩組測試：

| 測試 | 檢查什麼 |
| --- | --- |
| `BookingToolboxTests` | 工具清單有三個、每個工具的網頁都在 app 裡、連結的規則 |
| `BookingToolboxUITests` | 打開 app，首頁有三個工具；點進每個工具，按「下一步」看到小抄，按「上一步」回來 |

流程用兩台 Mac，一台 Xcode 比較舊，一台比較新。每一台都挑「這版 Xcode 對應的 iOS」的 iPhone 模擬器來跑，所以舊的那台順便測到舊一版的 iOS。用了哪一台模擬器，會寫在執行結果的頁面上。哪一台的 Xcode 真的找不到能用的模擬器，那一台就只編譯、不跑測試，也會寫明。

`docs/screens` 的截圖是 UI 測試跑的時候拍的。那個資料夾是空的時候，流程會把截圖放進去。想重拍就刪掉資料夾再 push。

在自己的 Mac 上也可以跑：Xcode 選單 **Product → Test**。

## 現況與已知限制

### 2026-12-31：第一版

實際驗證過的：

- GitHub 的兩台雲端 Mac 都編譯通過，並在 iPhone 模擬器上跑完兩組測試，都通過：`BookingToolboxTests` 9 個、`BookingToolboxUITests` 5 個。

  | Xcode | 模擬器 | 結果 |
  | --- | --- | --- |
  | 26.6 | iPhone 17，iOS 26.5 | 14 個測試通過 |
  | 16.4 | iPhone 16，iOS 18.5 | 14 個測試通過 |

- 上面三張截圖和 `docs/screens` 裡的另外四張，是 Xcode 26.6 那台在同一次測試拍的，七張都逐張看過：字、圖示和按鈕都有顯示，版面沒有跑掉。
- UI 測試做的事：打開 app，首頁有三個工具；每個工具都點進去，按「下一步」看到小抄，再按「上一步」回到第一步。小抄只有網頁自己的程式能顯示，所以這代表放在 app 裡的網頁有載入，程式也有執行。
- `python -m unittest discover -s tests` 的 28 個測試在 Windows 和 GitHub 上都通過。
- 放進 app 的三個網頁，本身在各自的 repo 用手機大小的瀏覽器畫面點過（見各 repo 的 README）。

還沒驗證的：

- 還沒有在真的 iPhone 上裝過。上面的安裝步驟是照 Apple 的文件寫的。
- 「訂票頁交給 Safari 打開」只測了規則，模擬器上沒有真的按，因為不想讓自動測試去連訂票網站。
- 在 app 裡按「複製」、撥電話、用 LINE 打開連結，還沒在真的 iPhone 上試過。
- 7 天到期後重裝，選過的條件會不會留著，還沒試過。

查過的問題：

- Xcode 16.4 那台 Mac 一開始沒有跑測試，只編譯。原因：那台 Mac 剛啟動的頭一分鐘，Xcode 列不出任何模擬器，雖然模擬器都裝著；用過一次 `simctl`（Xcode 附的模擬器管理指令）之後就全部列得出來。流程現在先用一次 `simctl` 再挑模擬器，改完後第一次就列得出來，那台也照常跑測試了。
- 同一台 Mac 裝了好幾版 Xcode 時，舊版 Xcode 也會列出新版 iOS 的模擬器。所以挑模擬器的規則改成：不挑比這版 Xcode 對應的 iOS 更新的。

已知限制：

- 只有 iPhone 的直向畫面。
- 小抄上寫「會開在新的分頁，要再看小抄，切回這一頁」。在 app 裡，訂票頁是交給 Safari 打開，要再看小抄是切回 app。這句是網頁原本的文字，app 沒有改它。
- 沒有通知。台鐵的開賣時間到了不會提醒。
- 工具的網頁更新後，要重新抄一次並重新安裝，app 才會是新的。

## 以後想上架 App Store

現在沒有上架。要上架的話，Apple 的 [Developer account overview](https://developer.apple.com/help/account/basics/about-your-developer-account) 寫著要先加入付費的 Apple Developer Program，app 也要通過 Apple 的[審核](https://developer.apple.com/app-store/review/guidelines/)。這個 app 還沒有對照審核規則檢查過。

## 授權

[MIT](LICENSE)
