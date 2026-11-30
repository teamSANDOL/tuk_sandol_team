# Docker Compose 체크리스트

## 어떤 compose 파일을 사용할지 결정

- [ ] 운영은 `docker-compose.yml` 기준으로 사용할지 결정함
- [ ] 개발은 `docker-compose.dev.yml` 기준으로 사용할지 결정함
- [ ] Keycloak/auth-relay는 별도 레포 `sandol-auth`(이 레포의 compose에는 없음)에서 띄운다는 점을 인지함

<details>
<summary>설정 방법 보기</summary>

- 운영 통합 실행은 보통 루트 `docker-compose.yml`을 기준으로 봅니다.
- 개발 중 코드 마운트와 build가 필요하면 `docker-compose.dev.yml`을 씁니다.
- Keycloak/auth-relay는 [sandol-auth](https://github.com/teamSANDOL/sandol-auth) 레포의 compose로 띄웁니다. 같은 서버에서는 `docker-compose.colocated.yml`을 겹쳐 `sandol_network`에 붙입니다. 전환 절차는 그 레포의 `docs/migration.md`를 봅니다.
- 이 문서는 compose 파일 선택과 구조 점검용입니다. env 값 채우기는 `./env-checklist.md`에서 관리합니다.
- 운영 데이터 디렉터리 생성 및 초기 파일 이관은 `./production-data-setup.md`를 함께 봅니다.

</details>

## 이미지 / 빌드 경로 확인

- [ ] 각 서비스가 `image:` 기반인지 `build:` 기반인지 확인함
- [ ] 배포할 태그(`TAG`) 사용 여부를 확인함
- [ ] dev compose의 build context가 실제 디렉터리와 일치함

<details>
<summary>설정 방법 보기</summary>

- 운영 compose는 주로 `image: ...:${TAG:-latest}`를 사용합니다.
- dev compose는 `build: ./서비스경로`를 사용하므로 각 경로가 실제 존재하는지 확인합니다.
- 운영 서버에서 사전 빌드 이미지를 쓸지, 서버에서 직접 build할지 먼저 정합니다.

### dev compose로 빌드하고 운영 compose로 실행할 때

- `docker-compose.dev.yml`은 주로 `build:`를 사용하고, 루트 `docker-compose.yml`은 주로 `image:`를 사용합니다.
- 따라서 dev compose로 이미지를 빌드한 뒤 운영 compose로 실행하려면, 운영 compose가 기대하는 `image:` 태그로 다시 맞춰야 합니다.
- 운영 compose가 기대하는 이미지 이름은 추측하지 말고 루트 `docker-compose.yml`의 `image:` 값을 기준으로 확인합니다.

예를 들어 `kakao-bot-service`는 아래 순서로 처리합니다.

```bash
docker compose -f docker-compose.dev.yml build kakao-bot-service
docker tag sandol_team-kakao-bot-service:latest sandol-sandol_kakao_bot_service:latest
docker compose up -d kakao-bot-service
```

이 예시에서:

- dev build 결과 이미지: `sandol_team-kakao-bot-service:latest`
- 운영 compose가 기대하는 이미지: `sandol-sandol_kakao_bot_service:${TAG:-latest}`

즉 `TAG`를 따로 주지 않는 기본 운영 실행에서는 `latest` 기준으로 태그를 맞춘 뒤 `docker compose up -d`를 실행합니다.

실제 빌드 결과 이미지 이름이 헷갈리면 아래 명령으로 먼저 확인합니다.

```bash
docker compose -f docker-compose.dev.yml images
docker compose config | grep -A5 'kakao-bot-service'
```

다른 서비스도 같은 방식으로, dev build 결과 이미지를 루트 `docker-compose.yml`의 `image:` 이름으로 맞춘 뒤 운영 compose로 실행합니다.

### 전체 컨테이너를 특정 TAG 기준으로 맞춰서 실행할 때

- 운영 compose는 각 서비스를 `image: ...:${TAG:-latest}` 형태로 참조합니다.
- 따라서 전체 서비스를 특정 태그로 맞춰 실행하려면, dev compose로 각 이미지를 빌드한 뒤 운영 compose가 기대하는 동일한 태그로 다시 태깅해야 합니다.
- 이때 핵심은 **운영 compose가 기대하는 모든 `image:` 이름과 태그를 먼저 확정한 뒤**, dev build 결과를 그 이름으로 맞추는 것입니다.

예를 들어 전체 서비스를 `v2026-06-04` 태그로 맞추려면 아래 순서로 진행합니다.

```bash
docker compose -f docker-compose.dev.yml build

docker tag sandol_team-kakao-bot-service:latest sandol-sandol_kakao_bot_service:v2026-06-04
docker tag sandol_team-meal-service:latest sandol-sandol_meal_service:v2026-06-04
docker tag sandol_team-meal-web:latest sandol-sandol_meal_web:v2026-06-04
docker tag sandol_team-static-info-service:latest sandol-sandol-static-info-service:v2026-06-04
docker tag sandol-handol-bff:latest sandol-handol-bff:v2026-06-04
docker tag sandol_team-classroom-timetable-service:latest sandol-sandol_classroom_timetable_service:v2026-06-04
docker tag sandol_team-notice-notification:latest sandol-sandol_notice_notification:v2026-06-04
docker tag sandol_team-auth-relay:latest sandol-auth-relay:v2026-06-04

TAG=v2026-06-04 docker compose up -d
```

이 절차에서는:

- dev compose build 결과는 보통 `${COMPOSE_PROJECT_NAME}-서비스명:latest` 형태로 생성되고
- 운영 compose 실행 시에는 `TAG=v2026-06-04`를 넘겨서 `docker-compose.yml`의 `image: ...:${TAG:-latest}`와 정확히 맞춥니다.

실제 빌드 결과 이미지 목록이 예상과 다르면 먼저 아래 명령으로 확인합니다.

```bash
docker compose -f docker-compose.dev.yml images
docker compose config | grep '^    image:'
```

특히 `COMPOSE_PROJECT_NAME`가 `sandol_team`이 아니면 dev build 결과 이미지 prefix도 달라질 수 있으므로,
태그 작업 전에는 항상 실제 생성된 이미지 이름을 먼저 확인하는 편이 안전합니다.

</details>

## 서비스 포함 범위 확인

- [ ] gateway 포함 여부 확인
- [ ] meal-service / kakao-bot / static-info / classroom / notice 포함 여부 확인
- [ ] handol-bff / handol-bff-worker(한돌이 앱 전용 서버와 푸시 워커) 포함 여부 확인
- [ ] keycloak / keycloak-db / auth-relay는 이 compose에 없고 sandol-auth 프로젝트가 떠 있는지 확인
- [ ] loki / prometheus / alloy / grafana 포함 여부 확인

<details>
<summary>설정 방법 보기</summary>

- 운영에 꼭 필요한 서비스만 올릴지, 모니터링 스택까지 같이 올릴지 먼저 정합니다.
- `docker-compose.yml`은 모니터링까지 같이 포함합니다.
- auth(Keycloak·auth-relay)는 sandol-auth 레포 compose를 따로 점검합니다.

</details>

## 루트 공통 도메인 env 확인

- [ ] 루트 `.env`에 `SERVICE_DOMAIN`이 설정되어 있음
- [ ] Keycloak의 `KC_HOSTNAME`(issuer)은 sandol-auth `.env`의 `KC_PUBLIC_URL`(전체 URL)로 정해짐을 인지함
- [ ] Keycloak 공개 주소가 `SERVICE_DOMAIN`과 다르면 루트 `.env`에도 같은 `KC_PUBLIC_URL`이 있음(handol-bff가 issuer 검증에 사용)

<details>
<summary>설정 방법 보기</summary>

- Keycloak 컨테이너의 `KC_HOSTNAME`은 sandol-auth 레포의 `KC_PUBLIC_URL`(기본 `https://sandori.kr/auth`)로 정해지고, 이 레포의 `SERVICE_DOMAIN`은 각 서비스의 공개 URL에 쓰입니다.
- `KC_PUBLIC_URL`을 바꾸면 issuer가 달라져 전원 재로그인이 필요합니다. 도메인 변경 시 두 값을 함께 바꾸고 gateway 경로와 각 서비스의 외부 URL도 함께 점검합니다.

</details>

## 포트 노출 확인

- [ ] gateway 외부 포트 확인
- [ ] grafana / prometheus / loki / alloy 노출 포트 확인
- [ ] 외부에서 직접 열 필요 없는 서비스가 노출되지 않는지 확인

<details>
<summary>설정 방법 보기</summary>

- 운영에선 보통 gateway만 외부 reverse proxy 뒤에 둡니다.
- monitoring 포트는 외부 공개 여부를 따로 결정해야 합니다.

</details>

## volume / 데이터 영속성 확인

- [ ] meal DB volume 확인
- [ ] kakao-bot SQLite DB bind mount 확인
- [ ] meal-service 파일 마운트 점검 (`student_cafeteria.json`, `meal_types.json`)
- [ ] notice DB volume 확인
- [ ] keycloak DB / keycloak data volume은 이 compose에서 정의하지 않음(sandol-auth가 기존 볼륨 `<COMPOSE_PROJECT_NAME>_keycloak_*`에 붙음). 이 compose에서 볼륨 정의를 지워도 실제 볼륨은 삭제되지 않음
- [ ] grafana / alloy / loki data volume 확인
- [ ] dev compose에서 bind mount가 의도대로 걸리는지 확인
- [ ] auth-relay `clients.json`와 static-info `school_info.json` bind mount 여부 확인
- [ ] handol-bff `data`(SQLite DB·올린 그림)와 `secrets`(Firebase 서비스 계정) bind mount 여부 확인

<details>
<summary>설정 방법 보기</summary>

- 운영 compose는 named volume 위주라 재기동 후 데이터 보존 여부를 확인합니다.
- 운영에서 bind mount하는 운영 데이터 파일은 repo 내부가 아니라 `${SANDOL_DATA_DIR:-/home/ubuntu/data/sandol}` 아래에서 관리하는 것을 기준으로 봅니다.
- dev compose는 bind mount를 많이 쓰므로 로컬 파일 변경이 컨테이너에 바로 반영되는 구조입니다.
- Keycloak과 각 DB 관련 volume은 특히 삭제하지 않도록 구분해 둡니다.

> 권장 운영 경로 예시
> - `${SANDOL_DATA_DIR:-/home/ubuntu/data/sandol}/auth-relay/clients.json`
> - `${SANDOL_DATA_DIR:-/home/ubuntu/data/sandol}/kakao-bot/kakao_bot_service.db`
> - `${SANDOL_DATA_DIR:-/home/ubuntu/data/sandol}/meal/meal_types.json`
> - `${SANDOL_DATA_DIR:-/home/ubuntu/data/sandol}/meal/student_cafeteria.json`
> - `${SANDOL_DATA_DIR:-/home/ubuntu/data/sandol}/static-info/school_info.json`
>
> 예외: `classroom-timetable-service`의 시간표 데이터는 git 관리 대상이라 repo 경로(`./sandol_classroom_timetable_service/data`)를 mount합니다.

> `meal-service`의 식사 타입 파일은 기본적으로 `/app/app/config/meal_types.json`을 읽으며,
> 운영에서는 `meal_types.json`만 관리 대상으로 보고, `test_meal_types.json`은 mount 대상에 포함하지 않습니다.
> 다만 현재 코드 경로는 초기 로딩 시점에만 이 파일을 참조하므로 동작 반영은 재기동/재생성 후 확인해야 합니다.

</details>

## depends_on / healthcheck 순서 확인

- [ ] gateway가 핵심 서비스 healthcheck 이후 올라오는지 확인
- [ ] meal-service가 meal-service-db 이후 올라오는지 확인(keycloak은 다른 프로젝트라 `depends_on` 대상이 아님. **sandol-auth가 healthy인 뒤에 루트를 `up`해야 함**: meal-service가 기동 시 Keycloak 서비스 계정 확인에 실패하면 종료하고, gateway가 meal-service healthy를 기다려 루트 `up`이 중단됨)
- [ ] notice-notification이 amqp / notice DB 이후 올라오는지 확인
- [ ] handol-bff가 db-backup 이후, handol-bff-worker가 handol-bff(스키마 생성) / amqp 이후 올라오는지 확인
- [ ] healthcheck endpoint/path가 현재 코드와 맞는지 확인

<details>
<summary>설정 방법 보기</summary>

- compose의 `depends_on.condition`이 실제 healthcheck와 연결되는지 봅니다.
- healthcheck path가 바뀌었는데 compose가 예전 path를 보는 경우가 없는지 확인합니다.
- startup 순서 문제는 서비스 장애처럼 보이기 쉬워서, env보다 먼저 compose에서 보는 게 좋습니다.

</details>

## 네트워크 / 서비스명 확인

- [ ] 모든 서비스가 `sandol_network`에 붙는지 확인
- [ ] 내부 URL이 compose 서비스명과 일치하는지 확인
- [ ] `keycloak`, `auth-relay`(sandol-auth가 `sandol_network`에 붙여 제공), `meal-service-db`, `notice-notification-db`, `amqp` 서비스명이 실제 코드 기본값과 맞는지 확인

<details>
<summary>설정 방법 보기</summary>

- 서비스 간 통신은 대부분 compose 서비스명 기반입니다.
- 예를 들어 `http://keycloak:8080`, `http://auth-relay:8000`, `meal-service-db`, `amqp` 같은 이름이 바뀌면 코드 기본값도 같이 맞춰야 합니다.
- 이 체크는 env 값 자체를 보는 게 아니라 compose 네이밍과 내부 DNS가 맞는지 확인하는 단계입니다.

</details>

## reverse proxy / gateway 경로 확인

- [ ] gateway config mount 경로 확인
- [ ] `sandol-gateway/gateway` 디렉터리가 실제 최신 설정인지 확인
- [ ] `/auth`, `/relay`, `/kakao-bot`, `/meal`, `/static-info`, `/bff`, `/classroom-timetable`, `/notice-notification`, `/grafana` 경로를 다시 확인

<details>
<summary>설정 방법 보기</summary>

- compose는 gateway 설정 디렉터리를 그대로 마운트합니다.
- 따라서 실제 운영에선 gateway repo의 route 파일이 최신인지가 중요합니다.
- 서비스 URL 문제가 날 때 env보다 gateway route가 먼저 어긋난 경우가 많으니 분리해서 확인합니다.

</details>

## sandol-auth(인증 스택) 연동 주의사항

- [ ] sandol-auth 프로젝트가 같은 서버에서 colocated 오버라이드로 떠 있는지 확인
- [ ] `sandol_network`, `sandol_keycloak_edge`는 이 compose가 만든 네트워크이므로 sandol-auth보다 먼저 기동됨을 인지함
- [ ] 이 compose를 `down`하면 sandol-auth의 컨테이너가 붙은 네트워크가 지워지지 않고 실패할 수 있음을 인지함

<details>
<summary>설정 방법 보기</summary>

- 기동 순서: 이 레포가 네트워크를 만든 뒤 sandol-auth를 올리고(`.env`의 `COMPOSE_FILE`로 colocated 적용, 또는 `-f docker-compose.yml -f docker-compose.colocated.yml`), healthy를 확인한 다음 이 레포를 `up`합니다.
- sandol-auth의 비밀값은 그 레포의 `.env`에서 관리하며, 이 레포 compose는 Keycloak 계정 키를 읽지 않고 `KC_PUBLIC_URL`·`KC_REALM`을 static-info와 handol-bff의 토큰 issuer 기대값(`KC_SERVER_URL`)으로 읽습니다(sandol-auth 값과 같게 두고, issuer 전환 시 함께 바꾸며 롤백 시 둘 다 원복). 분리 이전 커밋으로 롤백할 수 있는 동안에는 이 레포 `.env`의 `KC_DB_*`·`KEYCLOAK_ADMIN_*`·`SANDOL_DELETION_KEY·`SANDOL_DELETION_KEY_ID`를 지우지 않습니다(이전 compose의 db-backup이 `KC_DB_USERNAME` 없으면 실패).

</details>

## 로깅 / 모니터링 스택 확인

- [ ] `logging.driver=local` 정책 유지 여부 확인
- [ ] loki / prometheus / alloy / grafana를 같이 올릴지 결정함
- [ ] grafana subpath(`/grafana`) 관련 설정 확인
- [ ] 호스트 Docker 스토리지 드라이버가 `overlay2` 인지 확인함 (`docker info --format '{{.Driver}}'`)
- [ ] `overlay2` 전환을 한 경우, 롤백 절차(아래 `containerd-snapshotter: true` 명시)를 배포 기록에 남김

<details>
<summary>설정 방법 보기</summary>

- 운영 초기에 서비스만 먼저 올리고, 모니터링은 나중에 붙일 수도 있습니다.
- grafana는 subpath 기준 설정이 들어 있으니 reverse proxy와 맞는지 확인합니다.
- 로그 적재까지 같이 할지, 최소 기능만 먼저 올릴지 compose 단계에서 결정합니다.
- 루트 compose 기준 모니터링 설정은 루트 레포의 `config/monitoring/`, `config/rabbitmq/`를 우선 기준으로 봅니다. `sandol-log-manager`, `sandol_amqp` 서브모듈 안의 예시/독립 설정과 섞어서 수정하지 않습니다.
- 특히 Prometheus scrape target 변경은 `sandol-log-manager/config/prometheus/prometheus.yaml`이 아니라 루트 `config/monitoring/prometheus.yaml`에서 관리합니다.
- alloy의 cAdvisor 마운트는 `/sys:/sys:ro`, `/proc:/rootfs/proc:ro`, `/var/lib/docker:/rootfs/var/lib/docker:ro` 세 개입니다. 뒤의 두 줄은 세트라 하나만 넣으면 지표가 전부 0이 됩니다. 호스트 루트를 통째로 마운트(`/:/rootfs:ro`)해도 지표는 같지만 `/etc/shadow`·SSH 키·TLS 개인키까지 읽히므로 쓰지 않습니다(테스트 서버 실측으로 두 조합 동일 확인).
- Docker 29부터 스토리지 드라이버 기본값이 containerd 스냅샷터(`overlayfs`)입니다. 이 경우 cAdvisor가 컨테이너를 식별하지 못해 Grafana "컨테이너 자원" 보드가 전부 빕니다. alloy에 cgroup 마운트를 넣어도 마찬가지입니다.
- `/etc/docker/daemon.json`에 `{"features": {"containerd-snapshotter": false}}`를 넣고 도커를 재시작하면 `overlay2`로 돌아갑니다.
- **되돌릴 때 `daemon.json`을 지우는 것만으로는 부족합니다.** 도커는 데이터가 있는 스토어를 우선하므로, `overlay2`에 이미지가 하나라도 생긴 뒤에는 `{"features": {"containerd-snapshotter": true}}`를 명시해야 원래대로 돌아옵니다. 이걸 빠뜨리면 `overlay2`에 갇히고 `sandol-*` 이미지가 보이지 않아 스택이 뜨지 않습니다. 테스트 서버에서 실제로 발생했습니다.
- 전환하면 기존 이미지가 새 저장소에서 보이지 않습니다. `sandol-*` 이미지는 레지스트리에 없으므로 `docker save` / `docker load`로 옮기거나 다시 빌드해야 합니다.
- named volume은 `/var/lib/docker/volumes`에 별도로 있어 영향받지 않는 구조입니다. 다만 실측으로 확인하지는 않았으므로 DB 볼륨은 덤프를 떠두고 진행합니다.
- 두 저장소가 디스크에 공존하므로 이전 이미지는 지워지지 않습니다. 다만 위 항목대로 `containerd-snapshotter: true`를 명시해야 다시 보입니다.

</details>

## 실제 실행 전 최종 확인

- [ ] `sandol_meal_service` Alembic migration이 최신 head까지 적용되는지 확인함
- [ ] 식당 유형 변경 migration들(`external -> fixed_korean_buffet`, `vendor -> fixed_menu_restaurant`)과 `price` 컬럼 추가 migration이 함께 반영되는지 확인함
- [ ] 배포 전 meal DB 백업 또는 PITR 절차를 확보함 (`sandol_meal_service` migration rollback은 downgrade에 의존하지 않음)
- [ ] 운영 DB에서 `fixed_korean_buffet`, `variable_korean_buffet` 행 중 `price IS NULL` 인 데이터가 있는지 확인하고 필요 시 백필함
- [ ] 운영 DB에서 `vendor` 값이 남아 있는지 확인하고, 배포 후 `fixed_menu_restaurant`로 치환됐는지 검증함
- [ ] 운영 데이터의 한식 뷔페 seed 항목이 있다면 `student_cafeteria.json`에 `price`가 포함됐는지 확인함
- [ ] 새 앱 코드가 뜨기 전에 migration이 먼저 성공하도록 meal-service 재생성 순서를 점검함
- [ ] 사용할 compose 파일 조합이 정리됨
- [ ] 불필요한 서비스가 제외됐는지 확인
- [ ] named volume / bind mount 전략 확인
- [ ] healthcheck / depends_on / 네트워크 / 포트 확인 완료
- [ ] env 체크리스트와 compose 체크리스트를 따로 완료함

<details>
<summary>확인 방법 보기</summary>

- env 값 채우기는 `./env-checklist.md`에서 끝냅니다.
- compose 구조 점검은 이 문서에서 끝냅니다.
- 둘을 섞지 않고 따로 확인해야 어디서 문제가 나는지 빨리 찾을 수 있습니다.
- `sandol_meal_service`는 컨테이너 시작 시 `alembic upgrade head`를 먼저 수행하므로, migration 실패 시 앱이 정상 기동하지 않는 것을 기준으로 배포 순서를 잡습니다.
- 특히 식당 유형 데이터 rename migration들과 `price` 컬럼 migration이 연속으로 적용되므로, 구버전 writer가 남아 있는 상태로 배포하지 않는 편이 안전합니다.
- `price` 컬럼은 nullable로 추가되므로 스키마 자체는 안전하게 올라가지만, 운영상으로는 한식 뷔페 데이터의 가격 백필 여부를 별도로 확인해야 합니다.
- `vendor -> fixed_menu_restaurant` rename 이후에는 구버전 앱이 old literal(`vendor`)을 기대할 수 있으므로, 새 코드와 migration을 함께 배포하고 old app을 다시 띄우지 않는 것을 원칙으로 둡니다.

</details>
