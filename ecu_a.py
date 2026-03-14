import socket
import struct
import time
import threading
from common import build_someip, SERVICE_ID, METHOD_ID, SD_METHOD_ID, PORT, HOST, SD_OFFER

# ─────────────────────────────────────────
# RTOS 개념 반영
# Task 1 (고우선순위): Service Discovery - ECU 존재 알림
# Task 2 (저우선순위): 차속 신호 주기 송신
# ─────────────────────────────────────────

def task_service_discovery():
    """Task 1 - SD Offer 메시지 주기적으로 브로드캐스트 (1초 주기)"""
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    print("[ECU_A][SD] Service Discovery 시작 - ECU 존재 알림 중...")
    while True:
        payload = struct.pack(">BB", SD_OFFER, 0x01)  # type=OFFER, version=1
        msg = build_someip(SERVICE_ID, SD_METHOD_ID, payload)
        sock.sendto(msg, (HOST, PORT))
        print("[ECU_A][SD] Offer 송신 → ECU_B 탐색 중...")
        time.sleep(1)  # RTOS: 1초 주기 태스크

def task_send_speed():
    """Task 2 - 차속 신호 주기 송신 (2초 주기, 저우선순위)"""
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    speed = 0
    time.sleep(2)  # SD가 먼저 연결될 때까지 대기 (우선순위 반영)
    print("[ECU_A][SPEED] 차속 신호 송신 시작")
    while True:
        speed = (speed + 10) % 200
        payload = struct.pack(">H", speed)
        msg = build_someip(SERVICE_ID, METHOD_ID, payload)
        sock.sendto(msg, (HOST, PORT))
        print(f"[ECU_A][SPEED] 송신 → 차속: {speed} km/h")
        time.sleep(2)  # RTOS: 2초 주기 태스크

if __name__ == "__main__":
    # 두 태스크를 스레드로 실행 (RTOS 멀티태스킹 개념)
    t1 = threading.Thread(target=task_service_discovery, daemon=True)
    t2 = threading.Thread(target=task_send_speed, daemon=True)

    t1.start()  # 고우선순위 태스크 먼저 시작
    t2.start()

    print("[ECU_A] 모든 태스크 실행 중... (Ctrl+C로 종료)")
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print("\n[ECU_A] 종료")
