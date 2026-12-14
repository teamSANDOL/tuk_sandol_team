# Hotfix 배포 절차

이 문서는 운영 서버에서 특정 서비스 hotfix를 빠르게 반영할 때 사용합니다.
저장소 루트(`tuk_sandol_team`)에서 실행하는 것을 기준으로 합니다.

## 기본 원칙

- 먼저 상위 저장소를 최신화한 뒤, 필요한 submodule만 지정해서 업데이트합니다.
- DB 볼륨은 삭제하지 않습니다.
- hotfix 대상 서비스만 `--force-recreate`로 재생성합니다.
- 이미지 빌드가 필요한 서비스는 `docker-compose.dev.yml`로 먼저 빌드합니다. 운영 `docker-compose.yml`에는 `build:`가 없어 `up --build`는 이미지를 다시 빌드하지 않고 서버에 있는 옛 이미지를 그대로 띄웁니다. dev compose는 운영과 같은 `image:` 이름·태그(`sandol-*:${TAG:-latest}`)를 쓰므로 빌드 후 `up -d`만 하면 됩니다.
- 실행 전 `.env`와 서비스별 `.env`는 이미 운영 값으로 준비되어 있어야 합니다.

## Keycloak 테마 hotfix

`sandol_user_service/web/keycloak-theme` 변경만 반영하는 경우입니다. Keycloak·auth-relay는 별도 레포 [sandol-auth](https://github.com/teamSANDOL/sandol-auth)에서 관리하므로 **sandol-auth 디렉터리**에서 실행합니다(같은 서버 전환 기간에는 `docker compose -f docker-compose.yml -f docker-compose.colocated.yml ...`).

```bash
git pull
git submodule update --init --recursive sandol_user_service
# CSS·이미지가 바뀌었으면 gzip 캐시를 먼저 비운다(재시작해도 남아 브라우저에 옛 CSS가 나감, apple-login-setup.md 참고)
docker compose exec -T keycloak sh -c 'rm -rf /opt/keycloak/data/tmp/kc-gzip-cache/*' </dev/null
docker compose up -d --force-recreate keycloak
```

Keycloak 테마는 sandol-auth의 `docker-compose.yml`에서 다음 경로로 bind mount됩니다.

```text
./sandol_user_service/web/keycloak-theme:/opt/keycloak/themes:ro
```

따라서 테마 파일만 바뀐 경우에는 Keycloak 이미지를 다시 빌드할 필요가 없고,
컨테이너 재생성으로 변경된 파일을 다시 읽게 하면 됩니다.

## 시간표 데이터 hotfix

`sandol_classroom_timetable_service/data`(시간표 JSON, 건물 CSV)는 bind mount되므로 이미지 재빌드 없이 재생성만으로 반영됩니다.

```bash
git pull
git submodule update --init --recursive sandol_classroom_timetable_service
docker compose up -d --force-recreate classroom-timetable-service
```

## 특정 서비스 hotfix

서비스 코드가 submodule에 반영된 뒤 운영 서버에서 다음 패턴을 사용합니다.

```bash
git pull
git submodule update --init --recursive <submodule>
docker compose -f docker-compose.dev.yml build <compose-service>
docker compose up -d --no-deps --force-recreate <compose-service>
```

예시:

```bash
git pull
git submodule update --init --recursive sandol_kakao_bot_service
docker compose -f docker-compose.dev.yml build kakao-bot-service
docker compose up -d --no-deps --force-recreate kakao-bot-service
```

## 여러 서비스 hotfix

여러 submodule과 compose 서비스를 한 번에 반영할 수 있습니다. 아래 명령은 **sandol-auth 레포 디렉터리**(예: `~/sandol-auth`)에서 실행하며, 갱신되는 서브모듈도 그 레포의 것입니다. 이 레포(tuk_sandol_team)에서 실행하면 compose에 `keycloak`, `auth-relay` 서비스가 없어 `no such service`로 실패합니다.

```bash
git pull
git submodule update --init --recursive sandol_user_service sandol-auth-relay
docker compose up -d --build --force-recreate keycloak auth-relay
```

sandol-auth의 `docker-compose.yml`은 `auth-relay`에 `build:`가 있어 이 디렉터리에서는 `--build`가 실제로 빌드합니다. `keycloak`처럼 외부 이미지와 bind mount만 사용하는 서비스는 `--build` 영향이 없습니다.

## gateway 배포 (정적 파일 권한 보정)

gateway 정적 페이지(`sandol-gateway/gateway/landing`)를 반영할 때 사용합니다.
운영 서버 root umask가 0077이면 checkout한 파일이 600/700이 되어 nginx 작업 프로세스가 읽지 못해 403/404가 나므로, 재시작 전에 권한을 보정합니다.

```bash
git pull
git submodule update --init --recursive sandol-gateway
find sandol-gateway/gateway/landing -type d -exec chmod 755 {} +
find sandol-gateway/gateway/landing -type f -exec chmod 644 {} +
docker compose restart gateway
curl -s -o /dev/null -w "%{http_code}\n" http://localhost:8010/policies/privacy/
```

`200`이 나와야 정상입니다.

## 전체 submodule 동기화

운영 서버의 모든 submodule을 상위 저장소에 고정된 commit으로 맞출 때 사용합니다.

```bash
git pull
git submodule update --init --recursive
```

이 명령은 submodule의 `main` 최신 commit을 임의로 따라가지 않고,
상위 저장소가 가리키는 commit으로 맞춥니다.

## 확인 명령

배포 후 컨테이너 상태와 로그를 확인합니다.

```bash
docker compose ps
docker compose logs --tail=100 gateway
```

`keycloak`·`auth-relay`는 이 레포 compose에 없으므로 sandol-auth 디렉터리에서 확인합니다.

서비스별 로그 예시:

```bash
docker compose logs --tail=100 kakao-bot-service
docker compose logs --tail=100 auth-relay   # sandol-auth 디렉터리에서
```

## 주의사항

- `docker compose down -v`는 운영 DB와 Keycloak 데이터를 지울 수 있으므로 hotfix 배포에 사용하지 않습니다.
- submodule 내부에서 직접 `git pull origin main`을 실행하면 상위 저장소가 고정한 commit과 달라질 수 있습니다. 운영 배포는 `git submodule update --init --recursive <submodule>`을 우선 사용합니다.
- 상위 저장소에 submodule 포인터 commit이 반영되어 있어야 운영 서버가 같은 버전을 받을 수 있습니다.
- gateway 정적 파일 checkout 후에는 권한 보정(`chmod`)을 빠뜨리지 않습니다. umask 0077 서버에서는 보정 없이 403/404가 납니다.
