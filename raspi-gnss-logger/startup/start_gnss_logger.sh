#!/bin/bash

# 対象UUID（必要に応じて更新）
UUIDS=("4F47-028E")

# マウント先
MOUNT_POINT="/mnt/gnss_usb"

echo "[INFO] blkid 出力:"
blkid -c /dev/null

# すでにマウントされているか確認
if ! mountpoint -q "$MOUNT_POINT"; then
    for UUID in "${UUIDS[@]}"; do
        # blkidからUUIDに一致するデバイスを抽出
        DEV=$(blkid -c /dev/null | awk -v uuid="$UUID" '$0 ~ uuid {print $1}' | tr -d ':') >> "/home/superuser/tmp.log"

        echo "[DEBUG] UUID=$UUID"
        echo "[DEBUG] DEV=$DEV"
        echo -n "$DEV" | od -An -tx1 -c >> "/home/superuser/tmp.log"

        if [ -n "$DEV" ]; then
            echo "[INFO] UUID $UUID に対応するデバイス: $DEV"
            mkdir -p "$MOUNT_POINT"

            # ファイルシステムタイプを明示（vfat前提）
            if mount -t vfat "$DEV" "$MOUNT_POINT"; then
                echo "[INFO] USB ($UUID) を $MOUNT_POINT にマウントしました"
                break
            else
                echo "[ERROR] USB ($UUID) のマウントに失敗しました"
            fi
        else
            echo "[WARN] UUID $UUID に対応するデバイスが見つかりません"
        fi
    done
else
    echo "[INFO] すでに $MOUNT_POINT はマウントされています"
fi

# マウント成功時にGNSSロガー起動
if mountpoint -q "$MOUNT_POINT"; then
    echo "[INFO] GNSSロガーを起動します"
    /usr/bin/python3 /home/superuser/gnss_logger_raspie.py
else
    echo "[ERROR] USBメモリが見つからず、ログ書き込みを中止します"
    exit 1
fi
