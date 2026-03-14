import socket
import struct
import time
import threading
from common import *

# ─────────────────────────────────────────
# RTOS 개념 반영
# Task 1 (고우선순위): Service Discovery 수신 - ECU_A 탐색
# Task 2 (저우선순위): 차속 신호 수신 + 협조제어 판단
# ─────────────────────────────────────────

# 공유 상태값
ecu_a_discovered = False
last_received_time = None

def control_logic(speed: int) -> str:
    """협조제어 로직 - 차속에 따른 제어 명령"""
    if speed == 0:
        return "정지 상태 - 대기"
    elif speed < 60:
        return "저속 모드 - 일반 제어"
    elif speed < 120:
        return "중속 모드 - 안정화 제어"
    else:
        return "고속 모드 - 긴급 안전 제어"

def task_service_discovery():
    """Task 1 - SD Offer 수신 대기 (ECU_A 탐색)"""
    global ecu_a_discovered
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    sock.bind((HOST, PORT + 1))  # SD 전용 포트
    sock.settimeout(TIMEOUT)
    print("[ECU_B][SD] ECU_A 탐색 중...")

    while True:
        try:
            data, addr = sock.recvfrom(1024)
            service_id, method_id, payload = parse_someip(data)
            if method_id == SD_METHOD_ID:
                sd_type, version = struct.unpack(">BB", payload)
                if sd_type == SD_OFFER:
                    ecu_a_discovered = True
                    print(f"[ECU_B][SD] ECU_A 발견! → {addr[0]} (ver={version})")
        except socket.timeout:
            if ecu_a_discovered:
                print("[ECU_B][SD] ⚠️  ECU_A 응답 없음 - 연결 확인 필요")
                ecu_a_discovered = False

def task_receive_speed():
    """Task 2 - 차속 신호 수신 + 타임아웃 감지"""
    global last_received_time
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    sock.bind((HOST, PORT))
    sock.settimeout(TIMEOUT)
    print("[ECU_B][SPEED] 차속 신호 수신 대기 중...")

    while True:
        try:
            data, addr = sock.recvfrom(1024)
            service_id, method_id, payload = parse_someip(data)

            if service_id == SERVICE_ID and method_id == METHOD_ID:
                speed = struct.unpack(">H", payload)[0]
                last_received_time = time.time()
                action = control_logic(speed)
                print(f"[ECU_B][SPEED] 수신 ← 차속: {speed} km/h → {action}")

        except socket.timeout:
            # 에러 처리: 신호 유실 감지
            if last_received_time:
                elapsed = time.time() - last_received_time
                print(f"[ECU_B][ERROR] ⚠️  신호 유실 감지! 마지막 수신 후 {elapsed:.1f}초 경과")
            else:
                print("[ECU_B][ERROR] ⚠️  아직 신호 수신 없음 - ECU_A 확인 필요")

if __name__ == "__main__":
    t1 = threading.Thread(target=task_service_discovery, daemon=True)
    t2 = threading.Thread(target=task_receive_speed, daemon=True)

    t1.start()
    t2.start()

    print("[ECU_B] 모든 태스크 실행 중... (Ctrl+C로 종료)")
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print("\n[ECU_B] 종료")
