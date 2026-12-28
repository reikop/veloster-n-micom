[처음으로](../README.md) · [English summary](../README.en.md)

# 공개 표의 열과 집계 기준

모든 파일은 UTF-8 CSV이며 첫 줄이 열 이름이다. 식별자는 `0x`로 시작하는 16진수 문자열로 유지한다. 빈칸은 해당 연결을 확인하지 못했거나 적용 대상이 없는 경우다. `0x00`도 유효한 C7 번호다.

## [receive.csv](receive.csv) · 수신 등록 195개

다운로드 V141.260114의 마이컴 수신표에서 확인한 항목을 정리했다. 동일한 ID가 다른 컨트롤러에도 등록될 수 있으므로 `controller`와 `can_id`를 같이 사용한다.

| 열 | 의미 |
|---|---|
| `controller` | 분석한 펌웨어에서의 컨트롤러 번호 0, 1, 2 |
| `can_id` | 등록된 표준 CAN ID |
| `buffer` | `fixed`는 전용 버퍼, `shared`는 공유 버퍼 경유 |
| `route` | `periodic`은 C7 직접 연결, `transport`는 분할 전송 처리, `event`는 변화 이벤트, `unclassified`는 이번 분류 범위 밖인 컨트롤러 0과 1 |
| `c7` | 컨트롤러 2의 직접 연결이 있는 경우만 채움 |

## [c7.csv](c7.csv) · 내비 전달 번호 120개

한국형 6MT 장착 내비 V141.250902의 2026-10-28 공회전 10.027초 표본을 집계했다. 이 표는 전송된 바이트의 길이와 빈도만 담는다.

| 열 | 의미 |
|---|---|
| `c7` | 주기적 묶음 안의 전달 번호 |
| `can_id` | 수신표와 연결한 CAN ID. `0x3B`는 별도 버퍼이므로 빈칸 |
| `bytes` | 전달된 본문 길이(B). 원본 CAN DLC는 별도 확인이 필요함 |
| `records` | 이 전달 번호가 표본에 나타난 횟수 |
| `distinct_payloads` | 서로 다른 본문 수. 값이 1이면 그 구간의 본문이 고정됨 |

## [simulation.csv](simulation.csv) · 모의 시험 110행

10초 모의 시험 55가지 조건마다 v1과 v2를 한 번씩 비교했다. `suite`와 입력 조건 네 열을 함께 사용하면 두 설계의 행이 짝을 이룬다.

| 열 | 의미 |
|---|---|
| `suite` | `load` 부하 40조건, `sensitivity` CPU 비용 8조건, `stalls` 일시 점유 7조건 |
| `variant` | `v1`은 큐 128건, `v2`는 224건 |
| `frames_per_s` | 균등하게 도착하는 합성 입력 수(건/s) |
| `service_us` | 패킷당 전송 채널 점유 가정(µs) |
| `cycles_per_instruction` | 명령당 평균 클록 수 가정 |
| `stall_us` | 2초 이후 한 번 추가한 채널 점유 시간(µs). 0이면 추가 점유 없음 |
| `arrivals` | 10초간 입력 건수 |
| `submitted` | 전송에 제출한 건수. Android 수신 확인은 포함하지 않음 |
| `dropped` | 큐의 용량을 넘겨 버린 건수 |
| `pending` | 모의 시험 종료 시 큐에 남은 건수 |
| `peak_queue` | 시험 중 큐의 최고 점유 건수 |
| `p95_us`, `max_us` | 제출 건의 입력부터 모의 SPI 완료까지 지연의 95백분위와 최대(µs) |
| `c7_max_interval_us` | 순정 C7 묶음 간 최대 간격(µs) |

각 행에서 `arrivals = submitted + dropped + pending`이다. 저장소 루트에서 `python3 tools/lookup.py --check`를 실행하면 이 관계와 표 간 연결, 항목 수, 큐 범위를 확인한다. 실제 차량의 수신율 측정과 펌웨어 명령 재실행은 검산 범위에 포함되지 않는다.
