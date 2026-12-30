[처음으로](../README.md) · [English summary](../README.en.md)

# 모의 시험표의 열과 집계 기준

UTF-8 CSV이며 첫 줄이 열 이름이다.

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

각 행에서 `arrivals = submitted + dropped + pending`이다. 저장소 루트에서 `python3 tools/check.py`를 실행하면 이 관계와 항목 수, 큐 범위를 확인한다. 실제 차량의 수신율 측정과 펌웨어 명령 재실행은 검산 범위에 포함되지 않는다.
