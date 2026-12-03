from __future__ import annotations

import re
from typing import Literal,Mapping

from veriai_sdk.partner_gateway import AIAgentsGWClient

OpenClawAction=Literal["capabilities","certificate_status_resolve"]
_FINGERPRINT=re.compile(r"[0-9a-f]{64}")


class OpenClawAIAgentsGWSkill:
    """Two-action adapter; configuration and credential paths are not actions."""
    def __init__(self,client:AIAgentsGWClient): self._client=client
    @property
    def actions(self)->tuple[str,...]: return ("capabilities","certificate_status_resolve")
    def execute(self,action:OpenClawAction,arguments:Mapping[str,object]|None=None)->dict[str,object]:
        supplied=dict(arguments or {})
        if action=="capabilities":
            if supplied: raise ValueError("openclaw_action_arguments_invalid")
            return self._client.capabilities().model_dump(mode="json")
        if action=="certificate_status_resolve":
            if set(supplied)!={"fingerprint_sha256"} or not isinstance(supplied["fingerprint_sha256"],str) or _FINGERPRINT.fullmatch(supplied["fingerprint_sha256"]) is None: raise ValueError("openclaw_action_arguments_invalid")
            return self._client.certificate_status_resolve(supplied["fingerprint_sha256"]).model_dump(mode="json")
        raise ValueError("openclaw_action_not_allowed")
