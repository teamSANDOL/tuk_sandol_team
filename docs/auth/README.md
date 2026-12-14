# 인증 문서 인덱스

이 디렉터리는 산돌이 프로젝트의 인증 설계, 현재 운영 규칙, 향후 도입 예정 항목을 모아둔 공간입니다.

## 현재 운영 기준

- 현재 사실: Gateway는 토큰을 검증하지 않고 라우팅만 한다. meal·kakao-bot·static-info·auth-relay·classroom-timetable·notice-notification·grafana 라우트는 클라이언트가 보낸 `X-User-ID`를 그대로 전달하고, studyroom·handol-bff 라우트는 비운다. static-info(관리자 쓰기)와 handol-bff는 `Authorization` Bearer 토큰을 JWKS로 직접 검증하고, meal-service는 `X-User-ID` 헤더만으로 사용자를 정한다.
- 목표 규칙(2026-11-09 결정, 미완료): 업스트림이 Bearer 토큰을 JWKS로 검증하고 `sub`와 `X-User-ID`의 일치를 확인한다. `sub` 일치 검사를 구현한 서비스는 아직 없다.
- JWKS 관련 문서는 현재 사실과 목표 규칙을 구분해 읽습니다. 현재 적용된 서비스는 static-info·handol-bff뿐입니다.

## 문서 묶음

### 구조 이해

1. [용어 사전](./glossary.md)
2. [인증 기초 가이드](./auth-basics.md)
3. [MSA 서비스간 통신 인증 절차](./auth-msa-communication.md#msa-auth-understanding)
4. [챗봇(Auth-Relay) 인증](./auth-chatbot-auth-relay.md#auth-relay-understanding)
5. [Flutter WebView 인증(Auth-Relay 미사용)](./auth-flutter-webview.md)

### 구현/검증

1. [MSA 서비스간 통신 인증 절차](./auth-msa-communication.md#msa-auth-dev-guide)
2. [챗봇(Auth-Relay) 인증](./auth-chatbot-auth-relay.md#auth-relay-dev-guide)
3. [JWKS 검증 공통 모듈 제작 가이드라인](./jwks-common-module-guideline.md)
4. [JWKS 도입 전 검증 체크리스트](./jwks-validation-checklist.md)

## 권장 읽기 순서

- 처음 이해할 때: `glossary` → `auth-basics` → `auth-msa-communication` → `auth-chatbot-auth-relay`
- 바로 수정할 때: `auth-msa-communication` → `auth-chatbot-auth-relay` → `jwks-*`
