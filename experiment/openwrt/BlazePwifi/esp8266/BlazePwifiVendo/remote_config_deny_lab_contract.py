"""Pure source-level checks for the deny-only remote-config consumer."""
import re

from firmware_source_extract import extract_function, mask_non_code


def assert_source_contract(source: str, board: str) -> None:
    masked_source = mask_non_code(source)
    if len(re.findall(r"\bapplyRemoteConfig\s*\(", masked_source)) != 1:
        raise AssertionError(f"{board}: remote-config sentinel must remain definition-only")
    for helper in ("jsonString", "jsonTrue", "jsonInt"):
        if re.search(rf"\b{helper}\s*\(", masked_source):
            raise AssertionError(f"{board}: unauthenticated {helper} parser remains")
    if "remoteRevision" in masked_source:
        raise AssertionError(f"{board}: dormant remote revision state remains")
    apply_fn = extract_function(source, "void applyRemoteConfig(")
    masked_apply = mask_non_code(apply_fn)
    body_start = masked_apply.find("{")
    body_end = masked_apply.rfind("}")
    body = masked_apply[body_start + 1:body_end]
    if re.sub(r"\s+", "", body) != "(void)response;denyRemoteControl();":
        raise AssertionError(f"{board}: remote-config entrypoint is not deny-only")
