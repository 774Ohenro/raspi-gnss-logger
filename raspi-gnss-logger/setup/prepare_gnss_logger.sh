#!/bin/bash

echo "🔧prepare GNSS Logger 前準備スクリプト開始"

# 1. Python & pip 確認
echo "prepare 📦 Python & pip チェック..."
python3 --version || sudo apt install python3 -y
pip3 --version || sudo apt install python3-pip -y

# 2. 必要パッケージインストール
echo "prepare  なPythonパッケージインストール..."
pip3 install pyserial gpxpy pynmea2 pyubx2 --break-system-packages

# 3. GNSSデバイス確認
echo "prepare 🔍 GNSSデバイス確認..."
if [ -c /dev/ttyACM0 ]; then
    echo "✅ GNSSデバイス /dev/ttyACM0 検出"
else
    echo "⚠️ GNSSデバイスが見つかりません。接続を確認してください"
    exit 1
fi

# 4. ログ保存ディレクトリ作成
echo "📁 ログ保存ディレクトリ作成..."
mkdir -p ~/gnss_logs

# 5. 実行確認
echo "🚀 GNSS Logger 実行準備完了"
echo "例: python3 gnss_logger.py --port /dev/ttyACM0 --baudrate 9600 --output ~/gnss_logs/log_$(date +%Y%m%d_%H%M%S).txt"
