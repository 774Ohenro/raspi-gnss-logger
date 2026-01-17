
# on raspie
import sys
sys.stdout = open('/home/superuser/tmp/gnss_logger_stdout.log', 'a')
sys.stderr = open('/home/superuser/tmp/gnss_logger_stderr.log', 'a')
print("[DEBUG] start scrip")

import serial
from pyubx2 import UBXReader
from datetime import datetime
import csv
import os
import struct

# === 設定 ===
COM_PORT = "/dev/ttyACM0"  # GN-803Bの接続ポート for raspie
BAUDRATE = 115200

# === マウント判定 ===
def detect_log_dir():
    candidates = ['/mnt/gnss_usb1/logs', '/mnt/gnss_usb2/logs']
    for path in candidates:
        if os.path.ismount(os.path.dirname(path)) and os.access(path, os.W_OK):
            os.makedirs(path, exist_ok=True)
            return path
    raise RuntimeError("有効なGNSS USBログディレクトリが見つかりません")

# === ファイル名生成 ===
def get_unique_filename(log_dir, base_name):
    suffix = ''
    count = 0
    while os.path.exists(os.path.join(log_dir, base_name + suffix + '.csv')):
        suffix = f'_{chr(97 + count)}'  # a, b, c...
        count += 1
        if count >= 26:
            raise RuntimeError("ファイル名サフィックスが尽きました")
    return os.path.join(log_dir, base_name + suffix + '.csv')

# === メイン処理 ===
def main():
    LOG_DIR = detect_log_dir()
    #LOG_DIR = '/mnt/gnss_usb/logs'
    #os.makedirs(LOG_DIR, exist_ok=True)
    with serial.Serial(COM_PORT, BAUDRATE, timeout=1) as stream:
        ubr = UBXReader(stream, protfilter=2)  # UBXのみ
        print("Waiting for first NAV-PVT message...")

        # NAV-PVTを待って、時刻取得
        while True:
            raw_data, parsed = ubr.read()
            if raw_data:
                print(f"[DEBUG] raw_data length: {len(raw_data)} bytes")
                print(f"[DEBUG] raw_data(hex): {raw_data.hex()[:64]}...")
            else:
                print("[DEBUG] raw_data is none or empty")

            if parsed and parsed.identity == "NAV-PVT":
                print(dir(parsed))  # 利用可能な属性一覧を表示

                if parsed.validDate and parsed.validTime and parsed.fullyResolved:
                    dt = datetime(parsed.year, parsed.month, parsed.day,
                                  parsed.hour, parsed.min, parsed.second)
                    base_name = dt.strftime("%Y%m%d_%H%M%S")

                    pvt_filename = get_unique_filename(LOG_DIR, f"{base_name}_pvt")
                    sbas_filename = get_unique_filename(LOG_DIR, f"{base_name}_sbas")

                    print(f"PVTログ → {pvt_filename}")
                    print(f"日時は完全に解決されています → ログファイル名: {pvt_filename}")
                    break

        log_csv_data(pvt_filename, sbas_filename, ubr)

# === CSVログ記録 ===
def log_csv_data(pvt_filename, sbas_filename, ubr):
    with open(pvt_filename, 'w', newline='', encoding='utf-8') as pvt_file:
        pvt_writer = csv.writer(pvt_file)
        pvt_writer.writerow(['yyyy', 'mm', 'dd', 'hh', 'min', 'sec',
                             'lat', 'lon', 'height', 'fixType', 'numSV',
                             'odoDistance', 'odo_step', 'odo_std',
                             'hACC', 'vACC', 'headingVeh', 'gSpeed'])

        print(f"CSVログ記録開始 → {pvt_filename}, {sbas_filename}")

        odo_distance = None
        odo_step = None
        odo_std = None

        try:
            while True:
                raw_data, parsed = ubr.read()

                if parsed:
                    print(f"受信: {parsed.identity}")

                    if parsed.identity == "NAV-ODO":
                        odo_distance = parsed.totalDistance / 1000
                        odo_step = parsed.distance / 1000
                        odo_std = parsed.distanceStd / 1000

                    elif parsed.identity == "NAV-PVT":
                        dt = datetime(parsed.year, parsed.month, parsed.day,
                                      parsed.hour, parsed.min, parsed.second)
                        sec_float = parsed.second + parsed.nano / 1e9

                        row = [dt.year, dt.month, dt.day, dt.hour, dt.minute, sec_float,
                               parsed.lat, parsed.lon, parsed.hMSL,
                               parsed.fixType, parsed.numSV,
                               odo_distance, odo_step, odo_std,
                               parsed.hAcc / 1000, parsed.vAcc / 1000,
                               parsed.headVeh / 1e5, parsed.gSpeed / 1000]

                        pvt_writer.writerow(row)

        except KeyboardInterrupt:
            print("CSVログ記録を終了しました")

# === 実行 ===
if __name__ == "__main__":
    main()
