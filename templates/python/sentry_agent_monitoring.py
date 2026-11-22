"""Opt-in Sentry Python AI agent monitoring for HillStreet applications.

Call configure_sentry() once during app startup before constructing OpenAI.
Keep SENTRY_DSN private in app environment variables.
"""
import os


def _env_truthy(name: str) -> bool:
    return os.getenv(name, "false").strip().lower() in {"1", "yes", "true", "on"}


def configure_sentry() -> bool:
    """Initialize Sentry only when a DSN is configured."""
    dsn = os.getenv("SENTRY_DSN", "").strip()
    if not dsn:
        return False

    import sentry_sdk

    sample_rate = float(os.getenv("SENTRY_TRACES_SAMPLE_RATE", "0.1"))
    if not 0 <= sample_rate <= 1:
        raise ValueError("SENTRY_TRACES_SAMPLE_RATE must be between 0 and 1")

    capture_ai_content = _env_truthy("SENTRY_CAPTURE_AI_IO")
    sentry_sdk.init(
        dsn=dsn,
        traces_sample_rate=sample_rate,
        data_collection={"gen_ai": {"inputs": capture_ai_content, "outputs": capture_ai_content}},
        environment=os.getenv("SENTRY_ENVIRONMENT", "production"),
        release=os.getenv("SENTRY_RELEASE") or None,
    )
    return True


def annotate_session(*, conversation_id: str, user_id: str | None = None) -> None:
    """Attach opaque user/session attributes to the current Sentry scope.

    Use a request-scoped isolation mechanism in the hosting framework.
    A Sentry scope tag alone does not guarantee AI child spans carry the
    gen_ai.conversation.id attribute; validate spans before enabling.
    """
    import sentry_sdk

    if user_id:
        sentry_sdk.set_user({"id": user_id})
    sentry_sdk.set_tag("gen_ai.conversation.id", conversation_id)
