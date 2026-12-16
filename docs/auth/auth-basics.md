# 인증 기초 가이드 (초심자용)

이 문서는 인증/인가를 처음 접하는 개발자가 산돌이 인증 문서를 읽기 전에 알아야 할 핵심 개념을 설명한다.

## 공통 규약(필수)

현재 사실 / 목표 규칙 구분:

- 현재 사실과 목표 규칙은 [인증 문서 인덱스](./README.md#현재-운영-기준)를 따른다.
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

## 6) 가장 흔한 실수

- `X-User-ID` 문자열만 믿고 토큰 검증 생략
- `verify_signature=False`로 운영 코드 작성
- `iss`/`aud` 체크 누락
- refresh token을 로그에 출력하거나 평문 저장

## 7) 다음 문서 읽기 순서

1. [용어 사전](./glossary.md)
2. [챗봇(Auth-Relay) 인증](./auth-chatbot-auth-relay.md)
3. [MSA 서비스간 통신 인증 절차](./auth-msa-communication.md)
4. [JWKS 검증 공통 모듈 제작 가이드라인](./jwks-common-module-guideline.md)
5. [JWKS 도입 전 검증 체크리스트](./jwks-validation-checklist.md)

## 참고 문헌

- Keycloak OIDC: https://www.keycloak.org/securing-apps/oidc-layers
- OIDC Core 1.0: https://openid.net/specs/openid-connect-core-1_0.html
- OIDC Discovery 1.0: https://openid.net/specs/openid-connect-discovery-1_0.html
- RFC 7636 (PKCE): https://www.rfc-editor.org/rfc/rfc7636.html
- RFC 8252 (OAuth for Native Apps): https://www.rfc-editor.org/rfc/rfc8252.html
- RFC 8725 (JWT BCP): https://www.rfc-editor.org/rfc/rfc8725.html
- RFC 9068 (JWT Access Token Profile): https://www.rfc-editor.org/rfc/rfc9068.html
