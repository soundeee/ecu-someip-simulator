# ECU SOME/IP Communication Simulator

## 프로젝트 개요
자동차 ECU 간 SOME/IP 기반 협조제어를 시뮬레이션하는 프로젝트
CAN 기반으로 수행하던 ECU 간 PDU 협조제어를 Ethernet/SOME/IP 구조로 재현,
RTOS 멀티태스킹 개념을 소프트웨어 설계에 반영

## 배경
SOME/IP 프로토콜 기반의 ECU 간 통신 구조를 직접 구현 및 이해 제작

## 구현 내용

### 1. SOME/IP 프로토콜 직접 구현
- 외부 라이브러리 없이 Python socket으로 SOME/IP 헤더 직접 구현
- Service ID / Method ID / Length 필드 빅 엔디안 직렬화

### 2. Service Discovery (SD)
- ECU_A가 주기적으로 SD Offer 메시지 브로드캐스트
- ECU_B가 SD 메시지 수신 후 ECU_A 존재 확인
- ECU_A 응답 없을 시 연결 끊김 감지

### 3. RTOS 멀티태스킹 개념 반영
- SD 태스크 (고우선순위, 1초 주기)
- 차속 신호 송신 태스크 (저우선순위, 2초 주기)
- Python threading으로 RTOS Periodic Task 구조 구현

### 4. 에러 처리
- 타임아웃 기반 신호 유실 감지
- 마지막 수신 시간 기록 및 경과 시간 알림

## 프로젝트 구조
```
ecu_sim/
├── common.py   # SOME/IP 공통 상수 및 메시지 빌더/파서
├── ecu_a.py    # 차속 신호 송신 ECU (Publisher)
└── ecu_b.py    # 차속 신호 수신 + 협조제어 판단 ECU (Subscriber)
```

## 실행 방법:

**터미널 1:**
```bash
python3 ecu_b.py
```

**터미널 2:**
```bash
python3 ecu_a.py
```

## 기술 스택
- Python 3.10+
- Socket (UDP)
- Threading
- Struct (빅 엔디안 직렬화)

## 관련 기술 배경
- CAN/LIN/Ethernet 차량 통신 시스템 개발 경험 (3년)
- AUTOSAR 기반 BSW CDD 및 PDU 협조제어 configuration 경험
- UDS 진단 로직 구현 경험
