"""Pure source-analysis contract for controller request signing and action guards."""
import re

from firmware_source_extract import extract_function, mask_non_code

CREDENTIAL_GUARD = {
    "ESP8266": "if(!strlen(cfg.key) || !strlen(cfg.id)) return String();",
    "ESP32": "if(cfg.key.isEmpty() || cfg.id.isEmpty()) return String();",
}
POST_CREDENTIAL_GUARD = {
    "ESP8266": 'if(!strlen(cfg.key) || !strlen(cfg.id)) return "";',
    "ESP32": 'if(cfg.key.isEmpty() || cfg.id.isEmpty()) return "";',
}


def require(condition: bool, message: str) -> None:
    if not condition:
        raise AssertionError(message)


def edit_function(source: str, signature: str, old: str, new: str) -> str:
    function = extract_function(source, signature)
    require(old in function, f"mutation anchor missing in {signature}: {old}")
    changed = function.replace(old, new, 1)
    return source.replace(function, changed, 1)


def assert_contract(board: str, source: str) -> None:
    signed = extract_function(source, "String signedBody(")
    post = extract_function(source, "String post(")
    signed_code = mask_non_code(signed)
    post_code = mask_non_code(post)

    signed_guard = signed_code.find(CREDENTIAL_GUARD[board])
    nonce_at = signed_code.find("String n=")
    base_at = signed_code.find("String base=")
    digest_at = signed_code.find("String digest=hexDigest(base);")
    digest_check = signed_code.find("if(!validSha256Hex(digest)) return String();")
    require(0 <= signed_guard < nonce_at < base_at < digest_at < digest_check,
            f"{board}: signedBody must reject empty key/ID and invalid digest before serialization")

    validator_raw = extract_function(source, "bool validSha256Hex(")
    validator = mask_non_code(validator_raw)
    for token in (
        "if(digest.length()!=64) return false;",
        "for(size_t i=0;i<64;i++){",
        "char c=digest[i];",
    ):
        require(token in validator, f"{board}: SHA-256 digest validator missing {token!r}")
    validator_compact = re.sub(r"\s+", "", validator_raw)
    for token in ("c>='0'&&c<='9'", "c>='a'&&c<='f'", "c>='A'&&c<='F'"):
        require(token in validator_compact,
                f"{board}: SHA-256 digest validator missing hex range {token!r}")

    signed_compact = re.sub(r"\s+", "", signed)
    require('&sig="+digest;' in signed_compact,
            f"{board}: serialized request must use the validated digest")

    post_compact = re.sub(r"\s+", "", post)
    require('if(action!="register"&&action!="poll")return"";' in post_compact,
            f"{board}: post must allow only register and poll")
    action_at = post_compact.find('if(action!="register"&&action!="poll")return"";')
    post_guard = post_compact.find(re.sub(r"\s+", "", POST_CREDENTIAL_GUARD[board]))
    wifi_at = post_compact.find("WiFi.status()")
    body_at = post_compact.find("Stringbody=signedBody(action,pulses,target,forcedNonce);")
    body_check = post_compact.find('if(!body.length())return"";')
    client_at = post_compact.find("WiFiClientclient;")
    begin_at = post_compact.find("h.begin(client,url)")
    send_at = post_compact.find("h.POST(body)")
    require(0 <= action_at < post_guard < wifi_at < body_at < body_check < client_at < begin_at < send_at,
            f"{board}: action, credentials and nonempty body must be checked before HTTP dispatch")
    require("h.POST(signedBody(" not in post_compact,
            f"{board}: HTTP must send only the already-validated body")
