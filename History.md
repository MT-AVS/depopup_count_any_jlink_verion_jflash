# History

## 2026-12-24

English:

- Display the execution date as a version in the DOSshell startup output, for example `Version: 2026-12-24`.
- Add colored console text for detection, successful handling, and error messages.
- Add a real-time detection spinner and a count of handled windows.
- Improve the batch launcher by resolving the script with `%~dp0` and pausing after execution.
- Remove fixed console window position, size, and display mode settings.
- Add error messages for window enumeration and close failures.
- Keep Enter key fallback for cases where `window.close()` fails.

Chinese:

- 在 DOSshell 啟動輸出中顯示執行日期版本，例如 `Version: 2026-12-24`。
- 為監控輸出加入彩色文字，包含偵測、成功處理與錯誤訊息。
- 新增即時偵測動畫與已處理視窗數量計數。
- 改善批次啟動檔：使用 `%~dp0` 定位腳本，並在執行結束後暫停視窗。
- 移除固定 DOS視窗位置、大小與顯示模式設定。
- 增加視窗列舉與關閉失敗時的錯誤提示。
- 保留 `window.close()` 失敗時，以 Enter 鍵作為備援操作。

## 2026-11-27

English:

- Add J-Link popup window monitoring and automatic closing.
- Support a custom window title template; the default is `J-Link ... Warning`.
- Monitor `J-Flash Lite Info` windows by default as well.
- Support `...` as a wildcard for any text.
- Support command-line options for the polling interval and disabling Enter fallback.
- Add a batch file to launch the Python monitoring script.

Chinese:

- 新增 J-Link 彈出視窗監控與自動關閉功能。
- 支援自訂視窗標題範本；預設監控 `J-Link ... Warning`。
- 預設同時監控 `J-Flash Lite Info` 視窗。
- 支援以 `...` 作為任意文字萬用比對。
- 支援命令列參數設定輪詢間隔與停用 Enter 備援。
- 新增批次檔啟動 Python 監控腳本。
