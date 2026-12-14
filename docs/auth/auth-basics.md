# 인증 기초 가이드 (초심자용)

이 문서는 인증/인가를 처음 접하는 개발자가 산돌이 인증 문서를 읽기 전에 알아야 할 핵심 개념을 설명한다.

## 공통 규약(필수)

현재 사실 / 목표 규칙 구분:

- 현재 사실: Gateway는 토큰을 검증하지 않고 라우팅만 한다. meal·kakao-bot·static-info·auth-relay·classroom-timetable·notice-notification·grafana 라우트는 클라이언트가 보낸 `X-User-ID`를 그대로 전달하고, studyroom·handol-bff 라우트는 비운다. static-info(관리자 쓰기)와 handol-bff는 `Authorization` Bearer 토큰을 JWKS로 직접 검증하고, meal-service는 `X-User-ID` 헤더만으로 사용자를 정한다.
- 목표 규칙(2026-11-09 결정, 미완료): 업스트림이 Bearer 토큰을 JWKS로 검증하고 `sub`와 `X-User-ID`의 일치를 확인한다. `sub` 일치 검사를 구현한 서비스는 아직 없다.
- `X-User-ID` 헤더 값 자체는 인증 근거가 아니다.
- `401`은 인증 실패(헤더 누락, 토큰 무효/만료, `sub` 불일치), `403`은 인증 성공 후 권한 부족에만 사용한다.
- Relay 콜백 수락 조건은 서명(HMAC), timestamp, nonce 3가지 모두 통과다.

## 1) 인증과 인가의 차이

- 인증(Authentication): "이 요청이 누구인지" 확인
- 인가(Authorization): "이 사용자가 이 작업을 해도 되는지" 확인

실무에서는 보통 다음 순서로 처리한다.

1. 인증 실패 -> `401 Unauthorized`
2. 인증 성공, 권한 부족 -> `403 Forbidden`

```mermaid
flowchart TD
    A[요청 수신] --> B{인증 성공?}
    B -- 아니오 --> C[401 Unauthorized]
    B -- 예 --> D{권한 충분?}
    D -- 아니오 --> E[403 Forbidden]
    D -- 예 --> F[요청 처리 200/2xx]
```

## 2) 왜 토큰을 쓰는가

세션 쿠키 대신 JWT 기반 토큰을 사용하면 MSA 환경에서 서비스 간 확장이 쉽다.

- 클라이언트는 요청할 때 `Authorization: Bearer <token>`을 보냄
- 서비스는 토큰 서명/클레임을 검증한 뒤 요청을 처리
- 위 패턴은 일반적인 OAuth/OIDC 구조이며, 산돌이는 서비스마다 다르다(static-info 관리자 쓰기·handol-bff는 JWKS 검증, meal-service 등은 `X-User-ID` 신뢰). 전체 전환은 미완료다.

## 3) Access Token과 Refresh Token

- Access Token: 짧은 수명, API 호출용
- Refresh Token: Access Token 재발급용
- `offline_access`: 사용자가 앱을 닫아도 갱신 가능한 권한(민감도 높음)

## 4) OIDC Authorization Code + PKCE 흐름

간단히 말하면 아래와 같다.

1. 앱/서버가 로그인 페이지로 보냄
2. 사용자가 로그인 성공
3. 인증 서버가 "Authorization Code"를 돌려줌
4. 서버가 이 code를 토큰으로 교환
5. 이후 API는 Access Token으로 호출

```mermaid
sequenceDiagram
    autonumber
    participant User as 사용자
    participant App as 앱/서버
    participant Auth as 인증 서버
    participant API as MSA API

    App->>Auth: 로그인 요청 (PKCE challenge 포함)
    User->>Auth: 로그인 완료
    Auth-->>App: Authorization Code 반환
    App->>Auth: code + code_verifier로 토큰 교환
    Auth-->>App: Access Token 발급
    App->>API: Authorization: Bearer <token>
```

PKCE가 필요한 이유:

- 코드 탈취 공격 완화
- `code_verifier`를 가진 주체만 최종 토큰 교환 가능

## 5) JWKS 검증이란 무엇인가 (일부 서비스만 적용)

JWT는 서명이 붙어 있으므로, 서비스는 공개키로 이 서명을 검증해야 한다.

- 공개키 목록이 JWKS
- 토큰 header의 `kid`로 JWKS 키를 선택
- 서명 + `iss` + `aud` + 시간 클레임을 함께 검증
- 산돌이 프로젝트에서는 static-info(관리자 쓰기)와 handol-bff에만 적용돼 있고, 나머지 서비스는 전환 시 같은 기준을 적용한다.

## 6) 산돌이 프로젝트에서의 핵심 규칙

- Gateway가 전달하는 사용자 컨텍스트 헤더는 `X-User-ID`(대부분 라우트에서 클라이언트 값 그대로)
- `X-User-ID = sub` 강제 검증은 목표 규칙이며 구현한 서비스가 없다
- Gateway 경계 인증 검증은 현재 미적용
- JWKS 기반 검증은 static-info(관리자 쓰기)·handol-bff만 적용, 나머지 MSA는 미적용

## 7) 가장 흔한 실수

- `X-User-ID` 문자열만 믿고 토큰 검증 생략
- `verify_signature=False`로 운영 코드 작성
- `iss`/`aud` 체크 누락
- refresh token을 로그에 출력하거나 평문 저장

## 8) 다음 문서 읽기 순서

1. `docs/glossary.md`
2. `docs/auth/auth-chatbot-auth-relay.md`
3. `docs/auth/auth-msa-communication.md`
4. `docs/auth/jwks-common-module-guideline.md`
5. `docs/jwks-validation-checklist.md`

## 참고 문헌

- Keycloak OIDC: https://www.keycloak.org/securing-apps/oidc-layers
- OIDC Core 1.0: https://openid.net/specs/openid-connect-core-1_0.html
- OIDC Discovery 1.0: https://openid.net/specs/openid-connect-discovery-1_0.html
- RFC 7636 (PKCE): https://www.rfc-editor.org/rfc/rfc7636.html
- RFC 8252 (OAuth for Native Apps): https://www.rfc-editor.org/rfc/rfc8252.html
- RFC 8725 (JWT BCP): https://www.rfc-editor.org/rfc/rfc8725.html
- RFC 9068 (JWT Access Token Profile): https://www.rfc-editor.org/rfc/rfc9068.html
