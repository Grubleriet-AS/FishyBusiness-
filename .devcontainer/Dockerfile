FROM mcr.microsoft.com/devcontainers/python:3.12-bookworm

# Shared path so the browser installed as root here is found by the vscode user at runtime.
ENV PLAYWRIGHT_BROWSERS_PATH=/ms-playwright

RUN pip install --no-cache-dir playwright==1.63.0 requests pillow numpy pyproj \
 && python -m playwright install --with-deps chromium \
 && chmod -R a+rX /ms-playwright

# The PostgreSQL server for tests/sqltest.py; only the binaries are used (the test makes its own cluster in a temporary folder).
RUN apt-get update && apt-get install -y --no-install-recommends postgresql-15 && rm -rf /var/lib/apt/lists/*

# The Supabase CLI, to deploy the Edge Functions (supabase/functions/); checked against the release's own checksums.
ARG SUPABASE_CLI=3.5.0
RUN a=$(dpkg --print-architecture) && cd /tmp \
 && curl -fsSLO https://github.com/supabase/cli/releases/download/v${SUPABASE_CLI}/supabase_${SUPABASE_CLI}_linux_${a}.deb \
 && curl -fsSL https://github.com/supabase/cli/releases/download/v${SUPABASE_CLI}/checksums.txt | grep " supabase_${SUPABASE_CLI}_linux_${a}.deb$" | sha256sum -c - \
 && dpkg -i supabase_${SUPABASE_CLI}_linux_${a}.deb && rm supabase_*.deb && supabase --version

# A named volume takes its owner from the image on first mount; without this it is root-owned and Claude Code cannot log in.
RUN mkdir -p /home/vscode/.claude && chown vscode:vscode /home/vscode/.claude
