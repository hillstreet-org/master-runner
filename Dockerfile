# Organization-scoped shell runner; Railway does not provide a Docker daemon.
FROM ghcr.io/actions/actions-runner:latest

USER root
RUN apt-get update && apt-get install -y --no-install-recommends ca-certificates curl jq git && rm -rf /var/lib/apt/lists/*
COPY --chmod=755 entrypoint.sh /home/runner/entrypoint.sh
RUN chown runner:runner /home/runner/entrypoint.sh
USER runner
WORKDIR /home/runner
ENTRYPOINT ["/home/runner/entrypoint.sh"]
