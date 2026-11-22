# Python AI agent monitoring — reusable template

Based on the supplied Sentry SDK snippet and available Sentry AI Conversations documentation.

## Install into the Python application, NOT the Railway GitHub Actions runner

```bash
python -m pip install --upgrade "sentry-sdk>=2.70.0"
```

Copy `templates/python/sentry_agent_monitoring.py` into the app package and invoke `configure_sentry()` once before constructing any OpenAI clients. Do not add a second `sentry_sdk.init()` if that application already initializes Sentry: merge the options into the existing initializer instead.

Set these environment variables in the application service, not in source control:

- `SENTRY_DSN`: the DSN obtained from the **correct** Sentry project. The provided DSN has not yet been matched to a specific app and is intentionally not committed here.
- `SENTRY_TRACES_SAMPLE_RATE=0.1`: conservative default. The supplied `1.0` means 100% trace capture and can increase Sentry volume.
- `SENTRY_CAPTURE_AI_IO=false`: privacy-safe default; true records prompts and responses and should be enabled only with a clear data-handling policy and redaction.
- `SENTRY_ENVIRONMENT=production`: choose the actual environment name.
- `SENTRY_RELEASE`: deployed Git commit SHA (optional).

During each request/session, use `annotate_session(conversation_id=<opaque-chat-id>, user_id=<opaque-user-id>)` to attach identifiers to current scope. Do not send personal emails, messages, or API tokens as user IDs. A scope tag alone is not proof Sentry AI Conversations will group nested spans correctly: inspect recorded spans for **`gen_ai.conversation.id`** and follow the official instrumentation for your app/framework if it is absent.

## Verification without making a billable OpenAI call

- Run `python -m unittest discover -s tests -v` in the template repository.
- In a staging application with an existing authorized OpenAI request, confirm error/performance events and AI spans in the **matching Sentry project**. Never invoke the test OpenAI API just to prove integration without permission or cost limits.
- Validate environment and release mapping and correct per-session scope isolation.
- Start with low sampling and non-content telemetry; review retained events and cost before increasing.

## Status

**Template only.** This file does not install the SDK in a running app, configure its Railway/Supabase variables, or verify a production AI conversation. Do not modify an unrelated application or assign the supplied DSN across all projects.

Reference: https://skills.sentry.dev/agent-tracing (not retrievable from this environment at authoring time); https://docs.sentry.io/api/explore/list-an-organizations-ai-conversations/
