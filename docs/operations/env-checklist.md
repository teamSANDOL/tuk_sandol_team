# 환경 변수 체크리스트

## 루트 `.env`

- [ ] `SECRET_KEY`
- [ ] `GATEWAY_TRUSTED_PROXIES`
- [ ] `BFF_INTERNAL_ALLOWED_IPS`
- [ ] `COMPOSE_PROJECT_NAME`
- [ ] `SERVICE_DOMAIN`
- [ ] `KC_INTERNAL_URL` (선택)
- [ ] `SANDOL_DATA_DIR`
- [ ] `KAKAO_TOKEN_ENCRYPTION_KEY`
- [ ] `PG_EXPORTER_PASSWORD`
- [ ] `HANDOL_BFF_ADMIN_SESSION_KEY`
- [ ] `HANDOL_BFF_PUBLIC_BASE_URL` (선택)

<details>
<summary>설정 방법 보기</summary>

- `SECRET_KEY`: `python3 scripts/generate_secrets.py`로 생성한 값을 사용합니다.
- `GATEWAY_TRUSTED_PROXIES`: 게이트웨이 앞단 프록시 IP 목록(쉼표 구분)입니다. 값은 앞단 프록시(NPM, cloudflared 등)의 사설 IP입니다(서버별 값, 문서에 적지 않음). 빈 값이나 형식 오류는 게이트웨이 기동이 실패하며, 수정 후 `docker compose up -d gateway`로 컨테이너를 다시 만들어야 반영됩니다(`restart`는 바뀐 `.env`를 읽지 않음).
- `BFF_INTERNAL_ALLOWED_IPS`: 게이트웨이를 거쳐 handol-bff 회원 탈퇴 API(`DELETE /bff/internal/users/{sub}`)를 부를 수 있는 서버의 사설 IP 목록(쉼표 구분, IPv4/CIDR)입니다. auth-relay가 다른 서버에 있을 때만 그 서버 IP를 넣습니다(서버별 값, 문서에 적지 않음). 게이트웨이에 직접 연결한 주소로 판정하므로 앞단 프록시를 거친 요청은 통과하지 않습니다. 비우면 아무도 허용하지 않고, 형식 오류는 게이트웨이 기동이 실패합니다. 수정 후 `docker compose up -d gateway`로 컨테이너를 다시 만들어야 반영됩니다(`restart`는 바뀐 `.env`를 읽지 않음).
- `COMPOSE_PROJECT_NAME`: 기본값 `sandol_team`을 그대로 써도 됩니다.
- `SERVICE_DOMAIN`: 서비스 공통 도메인입니다. 각 서비스의 공개 URL 기준으로 쓰입니다. Keycloak 공개 주소(issuer)는 sandol-auth 레포의 `KC_PUBLIC_URL`로 따로 정합니다.
- `KC_PUBLIC_URL`(선택): handol-bff가 토큰 issuer 검증과 관리자 로그인 이동에 쓰는 Keycloak 공개 주소(`/auth` 포함)입니다. 비우면 `https://${SERVICE_DOMAIN}/auth`입니다. Keycloak 공개 주소가 `SERVICE_DOMAIN`과 다르면(예: `SERVICE_DOMAIN`과 issuer 도메인이 서로 다른 경우) sandol-auth `.env`와 같은 값을 루트 `.env`에도 둡니다. 맞지 않으면 handol-bff의 로그인 요청이 모두 401이 됩니다. 롤백 기간이 끝나 Keycloak 키를 정리할 때도 이 경우에는 지우지 않습니다.
- `KC_INTERNAL_URL`: 서비스→Keycloak 내부 호출 기준 주소(`/auth` 포함, 끝 슬래시 없음)입니다. 비우면 `http://keycloak:8080/auth`이며, static-info의 JWKS·토큰 URL, meal의 `KC_LOCAL_URL`, kakao-bot의 `KC_INTERNAL_URL`에 주입됩니다. 같은 서버(colocated)에서는 sandol-auth의 keycloak이 sandol_network에 붙으므로 기본값 그대로 두고, Keycloak을 다른 서버로 분리할 때만 새 서버 사설 주소로 바꿉니다.
- `SANDOL_DATA_DIR`: 운영용 bind mount 데이터 루트입니다. Ubuntu 서버 기준 `/home/ubuntu/data/sandol` 사용을 권장합니다. `~/data/...` 형태는 Compose에서 경로 확장이 불안정할 수 있어 쓰지 않고, 절대경로를 사용합니다.
- `KAKAO_TOKEN_ENCRYPTION_KEY`: 생성 스크립트 출력값을 그대로 복붙합니다.
- Keycloak 계정(`KC_DB_*`, `KEYCLOAK_ADMIN_*`)과 `KC_PUBLIC_URL`은 sandol-auth 레포의 `.env`에서 관리합니다. 기존 값을 그대로 복사해야 기존 DB·issuer가 유지됩니다. 루트 `.env`의 `KC_REALM`(기본 `Sandori`)도 static-info의 issuer 기대값·JWKS·토큰 URL에만 쓰이며, realm 이름을 바꿀 때 sandol-auth `KC_REALM`·각 서비스 `.env`의 `KC_REALM`과 함께 바꿉니다. 루트 `.env`의 `KC_PUBLIC_URL`은 static-info 토큰 issuer 기대값(`KC_SERVER_URL`)으로 쓰이므로 sandol-auth 값과 같게 두고, issuer 전환 시 둘 다 바꾸며 롤백 시 둘 다 원복합니다. 분리 이전 커밋으로 롤백할 수 있는 동안에는 루트 `.env`에서 `KC_DB_*`·`KEYCLOAK_ADMIN_*`도 지우지 않습니다(`SANDOL_DELETION_KEY`·`SANDOL_DELETION_KEY_ID`도 포함, 이전 compose의 Keycloak이 읽음)(이전 compose의 db-backup이 `KC_DB_USERNAME` 없으면 실패).
- `PG_EXPORTER_PASSWORD`: 생성 스크립트(`python3 scripts/generate_secrets.py`) 출력값을 사용합니다. 출력 중 해당 행을 `.env`에 적은 뒤 `./scripts/create-pg-exporter-role.sh`를 실행하면 meal·notice DB에 계정이 생깁니다(keycloak-db는 sandol-auth의 `scripts/create-pg-exporter-role.sh`). 값이 비어 있으면 스크립트가 이 순서를 다시 안내하고 종료합니다. 스크립트는 `.env`를 읽기만 하고 직접 고치지 않습니다. 여러 번 실행해도 결과가 같습니다.
- `HANDOL_BFF_ADMIN_SESSION_KEY`: handol-bff 관리자 화면(`/bff/admin`) 세션 쿠키 암호화용 Fernet 키입니다. 생성 스크립트 출력값을 사용합니다. 비우면 관리자 화면이 열리지 않습니다(앱 공개 API는 정상).
- `HANDOL_BFF_PUBLIC_BASE_URL`: handol-bff 공개 주소(끝 슬래시 없음)입니다. 비우면 `https://handol.app/bff`. 앱의 `bffBaseUrl`, Keycloak 관리자 client의 redirect URI(`{값}/admin-oauth/callback`), 운영자가 올린 그림 주소가 이 값을 씁니다.

</details>

## `handol-bff/.env`

> 없어도 handol-bff는 뜹니다(앱 공개 API만 동작). 관리자 화면을 쓰려면 아래 두 값이 필요합니다.

- [ ] `KC_CLIENT_ID`
- [ ] `KC_CLIENT_SECRET`
- [ ] `RELAY_CLIENT_SECRETS` (선택)
- [ ] `ASSET_HOSTS` (선택)

<details>
<summary>설정 방법 보기</summary>

- `KC_CLIENT_ID`: Keycloak의 handol-bff 관리자용 confidential client ID(예: `handol-bff-admin`)입니다. redirect URI에 `{HANDOL_BFF_PUBLIC_BASE_URL}/admin-oauth/callback`이 등록되어 있어야 합니다.
- `KC_CLIENT_SECRET`: Keycloak admin console에서 해당 client secret을 복사합니다.
- 권한은 이 client의 client 롤로 줍니다: `bff_admin`(전체), `bff_banner_editor`(배너 초안만), `bff_ota_publisher`(OTA). realm 롤 `global_admin`은 `bff_admin`과 같은 권한입니다.
- `RELAY_CLIENT_SECRETS`: 회원 탈퇴 때 `DELETE /bff/internal/users/{sub}`를 부르는 쪽과 나눠 갖는 HMAC 비밀입니다. 비우면 이 내부 API는 항상 거부합니다.
- `ASSET_HOSTS`: 배너 그림·아이콘 주소로 허용할 https 호스트(쉼표 구분)입니다. 비우면 https면 모두 허용합니다. 관리자 화면에서 올린 그림은 이 값과 상관없이 쓸 수 있습니다.
- 그 밖의 값(`ROOT_PATH`, `KC_SERVER_URL`, `KC_JWKS_URL`, `KC_TOKEN_URL`, `PUBLIC_BASE_URL`, `ADMIN_SESSION_KEY`, `RABBITMQ_URL`, `FIREBASE_CREDENTIALS_PATH`)은 compose가 주입하므로(environment가 env_file보다 우선) 이 파일에 적어도 무시됩니다. `KC_SERVER_URL`은 루트 `.env`의 `KC_PUBLIC_URL`(없으면 `SERVICE_DOMAIN`)에서 만들어집니다.
- Firebase 서비스 계정 파일 위치는 [운영 데이터 디렉터리 준비 가이드](./production-data-setup.md)를 봅니다.

</details>

## `sandol-auth-relay/.env`

> auth-relay는 sandol-auth 프로젝트에서 실행되며 같은 경로의 `sandol-auth-relay/.env`를 그 레포 안에서 읽습니다. 전환 기간에 루트 서브모듈에 남은 파일은 복사 원본으로만 씁니다.

- [ ] `BASE_URL`
- [ ] `JWT_SECRET`
- [ ] `LIT_ISSUER`
- [ ] `LIT_AUDIENCE`
- [ ] `STATE_TTL_SECONDS`
- [ ] `CHATBOT_CALLBACK_TIMEOUT_SECONDS`
- [ ] `RELAY_TO_CHATBOT_HMAC_SECRET`
- [ ] `REDIRECT_ALLOWLIST`
- [ ] `KAKAO_BOT_APP_ID`
- [ ] `KAKAO_WEBHOOK_PRIMARY_ADMIN_KEY`
- [ ] `KAKAO_WEBHOOK_ALLOWED_ADMIN_KEYS`

<details>
<summary>설정 방법 보기</summary>

- `BASE_URL`: 실제 운영 주소 기준으로 `https://도메인/relay` 형태로 입력합니다.
- `JWT_SECRET`: 생성 스크립트 출력값 사용.
- `LIT_ISSUER`, `LIT_AUDIENCE`: 기본값을 유지해도 되지만, 운영 정책이 있으면 맞춰 수정합니다.
- `STATE_TTL_SECONDS`, `CHATBOT_CALLBACK_TIMEOUT_SECONDS`: 기본값 유지 가능.
- `RELAY_TO_CHATBOT_HMAC_SECRET`: 생성 스크립트 출력값 사용.
- `REDIRECT_ALLOWLIST`: 허용할 redirect path prefix를 넣습니다. 기본 `/`면 전체 상대경로 허용입니다.
- `KAKAO_BOT_APP_ID`, `KAKAO_WEBHOOK_PRIMARY_ADMIN_KEY`, `KAKAO_WEBHOOK_ALLOWED_ADMIN_KEYS`: webhook 기능을 쓸 때만 실제 운영 값으로 채웁니다.
- 중요: `RELAY_TO_CHATBOT_HMAC_SECRET`는 kakao-bot의 `RELAY_CLIENT_SECRETS`와 같은 값이어야 합니다.

</details>

## `sandol_kakao_bot_service/.env`

- [ ] `DEBUG`
- [ ] `TIMEZONE`
- [ ] `BASE_URL`
- [ ] `LOGIN_CALLBACK_URL`
- [ ] `LOGIN_REDIRECT_AFTER`
- [ ] `DATABASE_URL`
- [ ] `CACHE_DIR`
- [ ] `AUTH_RELAY_URL`
- [ ] `MEAL_SERVICE_URL`
- [ ] `STATIC_INFO_SERVICE_URL`
- [ ] `NOTICE_SERVICE_URL`
- [ ] `CLASSROOM_TIMETABLE_SERVICE_URL`
- [ ] `KC_SERVER_URL`
- [ ] `KC_CLIENT_ID`
- [ ] `KC_REALM`
- [ ] `KC_CLIENT_SECRET`
- [ ] `TOKEN_ENCRYPTION_KEY`
- [ ] `RELAY_CLIENT_SECRETS`
- [ ] `NONCE_TTL_SECONDS`

<details>
<summary>설정 방법 보기</summary>

- `DEBUG`, `TIMEZONE`, `CACHE_DIR`, `NONCE_TTL_SECONDS`: 기본값 유지 가능.
- `BASE_URL`: 실제 운영 주소 기준 `https://도메인/kakao-bot`.
- `LOGIN_CALLBACK_URL`: `https://도메인/kakao-bot/users/callback`.
- `LOGIN_REDIRECT_AFTER`: 필요할 때만 입력.
- `DATABASE_URL`: 기본 sqlite를 써도 되고 운영 DB를 따로 쓰면 교체합니다.
- `AUTH_RELAY_URL`, `MEAL_SERVICE_URL`, `STATIC_INFO_SERVICE_URL`, `NOTICE_SERVICE_URL`, `CLASSROOM_TIMETABLE_SERVICE_URL`: 현재 compose 네트워크 기준 기본값을 유지하거나, 실제 배포 주소에 맞게 수정합니다.
- `KC_SERVER_URL`, `KC_CLIENT_ID`, `KC_REALM`: Keycloak 설정과 맞춰 입력합니다.
- `KC_CLIENT_SECRET`: Keycloak admin console에서 `sandol-kakao-bot` client secret을 복사합니다.
- `TOKEN_ENCRYPTION_KEY`: 루트 `KAKAO_TOKEN_ENCRYPTION_KEY`와 같은 값 사용.
- `RELAY_CLIENT_SECRETS`: auth-relay의 `RELAY_TO_CHATBOT_HMAC_SECRET`와 같은 값 사용.

</details>

## `sandol_meal_service/.env`

- [ ] `DEBUG`
- [ ] `SERVICE_ACCOUNT_SUB`
- [ ] `TIP_RESTAURANT_ID`
- [ ] `E_RESTAURANT_ID`
- [ ] `MEAL_TYPES_FILE_NAME`
- [ ] `USER_SERVICE_URL`
- [ ] `TIMEZONE`
- [ ] `DATABASE_URL`
- [ ] `KC_SERVER_URL`
- [ ] `KC_LOCAL_URL`
- [ ] `KC_CLIENT_ID`
- [ ] `KC_CLIENT_SECRET`
- [ ] `KC_REALM`
- [ ] `POSTGRES_DB`
- [ ] `POSTGRES_USER`
- [ ] `POSTGRES_PASSWORD`
- [ ] `POSTGRES_HOST`
- [ ] `POSTGRES_PORT`

<details>
<summary>설정 방법 보기</summary>

- `DEBUG`, `TIP_RESTAURANT_ID`, `E_RESTAURANT_ID`, `MEAL_TYPES_FILE_NAME`, `TIMEZONE`: 기본값 유지 가능.
- `USER_SERVICE_URL`: 현재 구조에서 실사용 여부와 무관하게 기본값 유지 가능.
- `DATABASE_URL`: 가장 쉬운 방식은 `.env.example` 값을 복붙한 뒤 비밀번호만 교체하는 것입니다.
- `POSTGRES_*`: `DATABASE_URL`을 쓰더라도 DB 컨테이너와 healthcheck 때문에 같이 맞춰두는 편이 안전합니다.
- `KC_SERVER_URL`: 외부에서 접근하는 Keycloak 주소.
- `KC_LOCAL_URL`: compose가 루트 `KC_INTERNAL_URL` 기준으로 주입하므로(environment가 env_file보다 우선) 서비스 `.env` 값은 무시됩니다.
- `KC_CLIENT_ID`: 보통 `sandol-meal-service`.
- `KC_CLIENT_SECRET`: Keycloak admin console에서 해당 client secret 복사.
- `SERVICE_ACCOUNT_SUB`: Keycloak의 `service-account-sandol-meal-service` 사용자 sub를 복사합니다.

</details>

## `sandol_notice_notification/.env`

- [ ] `NODE_ENV`
- [ ] `APP_PORT`
- [ ] `POSTGRES_HOST`
- [ ] `POSTGRES_PORT`
- [ ] `POSTGRES_USER`
- [ ] `POSTGRES_PASSWORD`
- [ ] `POSTGRES_DB`
- [ ] `AMQP_URL`
- [ ] `SCHOOL_NOTIFICATION_EXCHANGE`
- [ ] `SCHOOL_NOTIFICATIONS_TOPIC_NOTICE`
- [ ] `SCHOOL_NOTIFICATIONS_TOPIC_NOTICE_DORMITORY`
- [ ] `SCHOOL_NOTIFICATIONS_TOPIC_SHUTTLE_SCHEDULE`

<details>
<summary>설정 방법 보기</summary>

- 이 서비스는 `.env.example`이 약하므로 현재 `.env` 또는 `.env.dev`를 템플릿처럼 보는 게 가장 빠릅니다.
- `NODE_ENV`: 운영이면 `production`, 개발이면 `development`.
- `APP_PORT`: 보통 기존 값 유지.
- `POSTGRES_*`: notice DB 컨테이너와 맞는 값으로 설정.
- `AMQP_URL`: RabbitMQ 접속 주소 형식에 맞게 입력.
- `SCHOOL_NOTIFICATION_EXCHANGE`, `SCHOOL_NOTIFICATIONS_TOPIC_*`: 운영에서 쓰는 exchange/topic 이름을 그대로 유지하거나 메시지 시스템 정책에 맞게 넣습니다.

</details>

## 빠른 일관성 확인

- [ ] 루트 `KAKAO_TOKEN_ENCRYPTION_KEY` == kakao-bot `TOKEN_ENCRYPTION_KEY`
- [ ] auth-relay `RELAY_TO_CHATBOT_HMAC_SECRET` == kakao-bot `RELAY_CLIENT_SECRETS`
- [ ] 각 `KC_CLIENT_SECRET`가 실제 Keycloak client와 일치함
- [ ] `SERVICE_ACCOUNT_SUB`가 실제 meal service account sub와 일치함
- [ ] sandol-auth `KC_PUBLIC_URL`이 Keycloak 외부 주소, 루트 `KC_PUBLIC_URL`(static-info·handol-bff issuer), 각 서비스의 `KC_SERVER_URL` 기준과 일치함
- [ ] 실제 도메인/URL 값이 reverse proxy 경로와 일치함
- [ ] DB 계정 정보가 각 서비스 DB 컨테이너와 일치함

<details>
<summary>확인 방법 보기</summary>

- HMAC secret은 auth-relay와 kakao-bot에서 완전히 같은 문자열이어야 합니다.
- Kakao token encryption key는 루트와 kakao-bot 값이 같아야 합니다.
- sandol-auth `KC_PUBLIC_URL`은 그 compose에서 Keycloak `KC_HOSTNAME`으로 연결되므로, `KC_SERVER_URL`, gateway route, 외부 공개 URL과 함께 확인합니다.
- `KC_CLIENT_SECRET`는 Keycloak admin console의 client 설정 화면에서 다시 확인합니다.
- URL 값은 gateway route와 실제 운영 도메인 기준으로 다시 맞춰봅니다.
- DB 계정은 compose의 DB 컨테이너 env와 서비스 `.env`를 같이 비교합니다.

</details>
