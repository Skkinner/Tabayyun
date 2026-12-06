import os

from app.modules.discovery import stubs


class EnvSettings:
    @property
    def llm_mode(self):
        return os.getenv("LLM_MODE", "mock")


class GatewayResult:
    def __init__(self, output, prompt_version):
        self.output = output
        self.origin = "ai"
        self.prompt_version = prompt_version


def prompt_text(prompt):
    if isinstance(prompt, str):
        return prompt
    return prompt.text


def recorded_gateway(seen=None):
    def gateway(schema, prompt, images=(), *, module, route, effort="medium", user=None, **rest):
        text = prompt_text(prompt) + "\n\n---\n\n" + (user or "")
        if seen is not None:
            seen.append({"text": text, "module": module, "route": route, "effort": effort, "user": user})
        output = stubs.complete_structured(schema, text, route=route, effort=effort, module=module)
        return GatewayResult(output, "discovery/" + route + ".v1")

    return gateway
