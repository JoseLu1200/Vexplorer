"""Own Codex threads for the duration of one server-side model workflow."""
from contextlib import ExitStack, contextmanager
from contextvars import ContextVar
import json

from backend.app.agente.provider import ProviderError
from backend.app.agente.prompts import SYSTEM_PROMPT, VISION_SYSTEM_PROMPT


_workflow = ContextVar("codex_workflow", default=None)


@contextmanager
def model_workflow():
    with ExitStack() as stack:
        token = _workflow.set((stack, {}))
        try:
            yield
        finally:
            _workflow.reset(token)


class CodexWorkflowProvider:
    def __init__(self, settings, instructions=None):
        self.settings = settings
        self.instructions = instructions or (VISION_SYSTEM_PROMPT if settings.vision_enabled else SYSTEM_PROMPT)

    def create_response(self, *, previous_response_id, **kwargs):
        from tools.codex_subscription_provider import CodexSubscriptionProvider

        workflow = _workflow.get()
        if workflow is None:
            with model_workflow():
                return self.create_response(previous_response_id=previous_response_id, **kwargs)
        stack, conversations = workflow
        if previous_response_id is None:
            # Preserve nested argument types in the model context. The Codex tool
            # presentation can omit definitions referenced by a JSON Schema $ref.
            schemas = {tool["name"]: tool["parameters"] for tool in kwargs.get("tools", ())
                       if tool["parameters"].get("$defs")}
            instructions = self.instructions
            if schemas:
                instructions += "\nEsquemas completos de las herramientas (incluyen tipos anidados):\n"
                instructions += json.dumps(schemas, ensure_ascii=False, separators=(",", ":"))
            session = CodexSubscriptionProvider(self.settings, instructions=instructions)
            stack.callback(session.close)
        else:
            try:
                session = conversations.pop((self, previous_response_id))
            except KeyError:
                raise ProviderError("codex_history_mismatch") from None
        response = session.create_response(previous_response_id=previous_response_id, **kwargs)
        conversations[self, response.id] = session
        return response
