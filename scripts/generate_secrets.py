"""운영 배포용 비밀값을 생성한다. 대상 .env 파일별로 묶어 출력한다.

이미 운영 중인 키는 덮어쓰지 말 것: KAKAO_TOKEN_ENCRYPTION_KEY를 바꾸면 저장된 토큰을
복호화할 수 없고, KC_DB_PASSWORD·POSTGRES_PASSWORD는 기존 DB 볼륨에 적용되지 않아
접속이 실패한다. 빠진 키만 골라 추가한다.

같은 값을 여러 파일에 넣어야 하는 키(RELAY_*, ISSUE_LINK, SANDOL_DELETION_KEY)는 한 번만
생성해 각 파일에 같은 값으로 출력한다. 외부에서 발급받는 값(카카오, Apple, HOLIDAY_API_KEY,
Keycloak client secret 등)은 생성 대상이 아니다.

사용: python scripts/generate_secrets.py          # 값 생성
      python scripts/generate_secrets.py --check  # 자가 점검(값은 출력하지 않음)
"""

import sys
from base64 import b64decode, b64encode, urlsafe_b64decode, urlsafe_b64encode
from os import urandom
from secrets import token_hex, token_urlsafe

DELETION_KEY_BYTES = 32


def generate() -> dict[str, dict[str, str]]:
    """대상 파일 -> {키: 값} 형태로 비밀값을 만든다."""
    relay_hmac = token_urlsafe(32)  # relay 서명 <-> kakao-bot 검증
    issue_link = token_urlsafe(32)  # kakao-bot 요청 서명 <-> relay 검증
    # AES-256-GCM 키: 표준 Base64(32바이트). relay는 b64decode(validate=True)로 읽는다.
    deletion_key = b64encode(urandom(DELETION_KEY_BYTES)).decode()
    # 이 값은 URL과 SQL을 거치므로 특수 문자가 없는 hex 형식을 사용한다.
    meal_db_password = token_hex(24)
    # 루트(meal·notice exporter)와 sandol-auth(keycloak-db exporter)가 같은 값을 쓴다.
    pg_exporter = token_hex(24)
    return {
        "루트 .env": {
            "SECRET_KEY": token_urlsafe(32),
            "KAKAO_TOKEN_ENCRYPTION_KEY": urlsafe_b64encode(urandom(32)).decode(),
            "PG_EXPORTER_PASSWORD": pg_exporter,
            # static-info 관리자 세션: Fernet 키(urlsafe Base64 32바이트)
            "STATIC_INFO_ADMIN_SESSION_KEY": urlsafe_b64encode(urandom(32)).decode(),
            # handol-bff 관리자 세션: Fernet 키
            "HANDOL_BFF_ADMIN_SESSION_KEY": urlsafe_b64encode(urandom(32)).decode(),
        },
        "sandol-auth .env": {
            "KC_DB_PASSWORD": token_urlsafe(24),
            "KEYCLOAK_ADMIN_PASSWORD": token_urlsafe(24),
            "PG_EXPORTER_PASSWORD": pg_exporter,
            "SANDOL_DELETION_KEY": deletion_key,
            "SANDOL_DELETION_KEY_ID": "v1",
        },
        "sandol-auth sandol-auth-relay/.env": {
            "JWT_SECRET": token_urlsafe(32),
            "RELAY_TO_CHATBOT_HMAC_SECRET": relay_hmac,
            "SANDOL_KAKAO_BOT__ISSUE_LINK_SECRET": issue_link,
            "SANDOL_DELETION_KEY": deletion_key,
            "SANDOL_DELETION_KEY_ID": "v1",
        },
        "sandol_kakao_bot_service/.env": {
            "RELAY_CLIENT_SECRETS": relay_hmac,
            "RELAY_ISSUE_LINK_SECRET": issue_link,
        },
        "sandol_meal_service/.env": {
            "POSTGRES_PASSWORD": meal_db_password,
            "DATABASE_URL": (
                "postgresql+asyncpg://postgres:"
                f"{meal_db_password}@meal-service-db:5432/meal_service"
            ),
        },
    }


def ensure(condition: bool, message: str) -> None:
    """python -O에서도 동작하도록 assert 대신 예외로 점검한다."""
    if not condition:
        raise SystemExit(f"check FAILED: {message}")


def check() -> None:
    """형식과 공유 키 일치를 확인한다. 값은 출력하지 않는다."""
    groups = generate()
    root, auth = groups["루트 .env"], groups["sandol-auth .env"]
    relay = groups["sandol-auth sandol-auth-relay/.env"]
    bot = groups["sandol_kakao_bot_service/.env"]
    meal = groups["sandol_meal_service/.env"]
    for key in (auth["SANDOL_DELETION_KEY"], relay["SANDOL_DELETION_KEY"]):
        ensure(
            len(b64decode(key, validate=True)) == DELETION_KEY_BYTES,
            "SANDOL_DELETION_KEY는 32바이트여야 한다",
        )
    ensure(
        auth["SANDOL_DELETION_KEY"] == relay["SANDOL_DELETION_KEY"],
        "SANDOL_DELETION_KEY 불일치",
    )
    ensure(
        auth["SANDOL_DELETION_KEY_ID"] == relay["SANDOL_DELETION_KEY_ID"] == "v1",
        "SANDOL_DELETION_KEY_ID 불일치",
    )
    ensure(
        relay["RELAY_TO_CHATBOT_HMAC_SECRET"] == bot["RELAY_CLIENT_SECRETS"],
        "relay HMAC 비밀 불일치",
    )
    issue_link = relay["SANDOL_KAKAO_BOT__ISSUE_LINK_SECRET"]
    ensure(issue_link == bot["RELAY_ISSUE_LINK_SECRET"], "issue_link 비밀 불일치")
    ensure(issue_link != bot["RELAY_CLIENT_SECRETS"], "issue_link와 HMAC 비밀이 같음")
    ensure(
        root["PG_EXPORTER_PASSWORD"] == auth["PG_EXPORTER_PASSWORD"],
        "PG_EXPORTER_PASSWORD 불일치",
    )
    for name in (
        "STATIC_INFO_ADMIN_SESSION_KEY",
        "HANDOL_BFF_ADMIN_SESSION_KEY",
        "KAKAO_TOKEN_ENCRYPTION_KEY",
    ):
        ensure(len(urlsafe_b64decode(root[name])) == 32, f"{name}은 Fernet 키 형식")
    ensure(
        meal["DATABASE_URL"].count(meal["POSTGRES_PASSWORD"]) == 1,
        "meal DATABASE_URL 비밀번호 불일치",
    )
    print("check OK")


def main() -> None:
    if "--check" in sys.argv[1:]:
        check()
        return
    print("# 신규 배포 전용. 이미 운영 중인 키는 덮어쓰지 말 것.")
    print("# KAKAO_TOKEN_ENCRYPTION_KEY를 바꾸면 저장된 토큰을 복호화할 수 없고,")
    print("# KC_DB_PASSWORD·POSTGRES_PASSWORD는 기존 DB 볼륨에 적용되지 않아 접속이 실패한다.")
    print("# 빠진 키만 골라 추가한다. '# sandol-auth ...' 블록은 sandol-auth 레포 쪽 파일에 넣는다.")
    print()
    for target, values in generate().items():
        print(f"# {target}")
        for key, value in values.items():
            print(f"{key}={value}")
        print()


if __name__ == "__main__":
    main()
