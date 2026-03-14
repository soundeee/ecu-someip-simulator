import struct

# SOME/IP 상수
SERVICE_ID   = 0x1234
METHOD_ID    = 0x0001
SD_METHOD_ID = 0xFFFF  # Service Discovery 전용 ID
PORT         = 30490
HOST         = "127.0.0.1"
TIMEOUT      = 3.0  # 타임아웃 3초

# SD 메시지 타입
SD_OFFER     = 0x01
SD_SUBSCRIBE = 0x02

def build_someip(service_id, method_id, payload: bytes) -> bytes:
    header = struct.pack(">HHIH", service_id, method_id, 10 + len(payload), 0x0001)
    return header + payload

def parse_someip(data: bytes):
    if len(data) < 10:
        return None, None, None
    service_id, method_id, length, _ = struct.unpack(">HHIH", data[:10])
    payload = data[10:]
    return service_id, method_id, payload

