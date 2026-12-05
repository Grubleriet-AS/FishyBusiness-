FROM mcr.microsoft.com/devcontainers/python:3.12-bookworm

# Shared path so the browser installed as root here is found by the vscode user at runtime.
ENV PLAYWRIGHT_BROWSERS_PATH=/ms-playwright

RUN pip install --no-cache-dir playwright==1.63.0 requests pillow numpy pyproj \
 && python -m playwright install --with-deps chromium \
 && chmod -R a+rX /ms-playwright

# A named volume takes its owner from the image on first mount; without this it is root-owned and Claude Code cannot log in.
RUN mkdir -p /home/vscode/.claude && chown vscode:vscode /home/vscode/.claude
