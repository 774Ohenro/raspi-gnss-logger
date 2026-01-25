GNSS Logger for Raspberry Pi
Raspberry Pi Zero と GN803（u‑blox 8030 系）を使用して GNSS ログを取得するための、実運用環境を完全に再現できる構成をまとめたリポジトリです。
USB メモリへの直接ログ保存、systemd による自動起動、セットアップスクリプトによる環境再構築など、長時間安定運用を前提に設計されています。

📌 このリポジトリでできること
- Raspberry Pi Zero + GN803 を使った GNSS ログ取得
- NMEA / UBX の両方に対応
- USB メモリへ直接ログ保存（内部ストレージを使わない安全設計）
- systemd による自動起動
- セットアップスクリプトで環境を完全再現
- 再接続処理・例外処理を含む常時稼働ロガー

📁 ディレクトリ構


├── scripts/
│   └── gnss_logger_raspie.py        # GNSS ログ取得の本体スクリプト
├── startup/
│   └── start_gnss_logger.sh         # 手動起動用スクリプト
├── setup/
│   └── prepare_gnss_logger.sh       # 環境構築スクリプト
├── config/
│   └── gnss_logger.service          # systemd 自動起動設定


🖥️ 動作環境
項目	内容
Raspberry Pi	Raspberry Pi Zero
OS	Raspbian GNU/Linux 12 (bookworm)
カーネル	Linux 6.12.25（armv6l）
GNSS モジュール	GN803（内部は u‑blox 8030 系と推定）
Python	Python 3.11.2
ログ保存先	USB メモリ（例：/mnt/gnss_usb/gnss_logs/）

🛰️ GNSS モジュールの接続
1. GN803 を USB 接続
接続すると自動的に以下のデバイスとして認識されます：
/dev/ttyACM0


2. 認識確認
ls /dev/ttyACM*


3. USB メモリ（ログ保存用）
推奨マウントポイント：
/mnt/gnss_usb


確認：
lsblk
sudo mount /dev/sda1 /mnt/gnss_usb


4. 詳細確認（必要に応じて）
dmesg | grep -i tty


注意点
- Pi Zero は電力に余裕がないため、セルフパワー USB ハブ推奨
- /dev/ttyACM0 が見えない場合はケーブル・電力不足を疑う

🔧 セットアップ手順
必要な Python パッケージ
- pyserial
- pynmea2
- pyubx2
- gpxpy
手動インストール例：
pip3 install pyserial pynmea2 pyubx2 gpxpy --break-system-packages



🔧 自動セットアップ（推奨）
prepare_gnss_logger.sh の目的
Raspberry Pi を初期化したあとでも、このスクリプトを実行するだけで
GNSS ロガー環境を完全に再現できるようにするためのもの。
実行方法
chmod +x setup/prepare_gnss_logger.sh
./setup/prepare_gnss_logger.sh


実行される内容
- Python3 / pip3 の存在確認
- 必要パッケージのインストール
- GNSS デバイス（/dev/ttyACM0）の検出
- ログ保存ディレクトリの作成
- 起動方法の案内
注意点
- GNSS モジュール未接続だと停止
- インターネット接続が必要
- 初回セットアップ時に 1 回だけ実行すれば十分

▶️ 手動起動
start_gnss_logger.sh
chmod +x startup/start_gnss_logger.sh
./startup/start_gnss_logger.sh


実行内容：
- /dev/ttyACM0 の確認
- USB メモリの確認
- Python ロガー本体の起動
ログ保存例：
/mnt/gnss_usb/gnss_logs/log_YYYYMMDD_HHMMSS.txt



🚀 自動起動（systemd）
1. サービスファイルを配置
sudo cp config/gnss_logger.service /etc/systemd/system/


2. systemd に読み込ませる
sudo systemctl daemon-reload


3. 自動起動を有効化
sudo systemctl enable gnss_logger.service


4. 今すぐ起動
sudo systemctl start gnss_logger.service


5. 状態確認
systemctl status gnss_logger.service


出力先：
- 標準出力：/tmp/gnss_logger_stdout.log
- 標準エラー：/tmp/gnss_logger_stderr.log
注意点
- USB メモリがマウントされていないとログ保存不可
- superuser 以外で運用する場合は User= の変更が必要

📄 GNSS ロガー本体（gnss_logger_raspie.py）
主な機能
- /dev/ttyACM0 から GNSS データを読み取り
- NMEA（GGA / RMC など）をパース
- UBX メッセージの処理（必要に応じて）
- タイムスタンプ付きでログ保存
- 例外発生時の自動再接続
- USB メモリ上に永続保存
手動実行
python3 scripts/gnss_logger_raspie.py



📁 ログの保存構造
保存先：
/mnt/gnss_usb/gnss_logs/


例：
20250120_153012_pvt.txt
20250120_160001_pvt.txt


命名規則：
YYYYMMDD_HHMMSS_pvt.txt


内容：
- NMEA 文（1 行 1 文）
- UBX バイナリ（必要に応じて）

🛠️ トラブルシューティング
/dev/ttyACM0 が見つからない
- ケーブルの接触不良
- 電力不足（Pi Zero は特に起きやすい）
- dmesg | grep -i tty で認識状況を確認
USB メモリにログが保存されない
- /mnt/gnss_usb がマウントされていない
- 権限不足
- systemd の ExecStart のパスが誤っている
systemd で起動しない
- sudo systemctl daemon-reload を忘れている
- User= の設定が実環境と一致していない
- ログは /tmp/ に出るため、再起動で消える点に注意

📎 補足（任意で追加可能）
- 配線図
- 写真
- 運用上の注意点
- 既知の問題と対処
