# PeopleSearch.im local MCP server (stdio) as a container, built from the published PyPI package.
#   docker run -i --rm -e PEOPLESEARCH_API_KEY ghcr.io/founden-bot/peoplesearch-mcp
FROM python:3.13-slim

# Docker MCP Catalog builds without build args, so the default is the current PyPI release (the release workflow passes its tag).
ARG VERSION=0.1.0
LABEL io.modelcontextprotocol.server.name="im.peoplesearch/email-finder" \
      org.opencontainers.image.title="peoplesearch-mcp" \
      org.opencontainers.image.description="MCP server for PeopleSearch.im: B2B people search, verified work emails, LinkedIn lookups and company intelligence" \
      org.opencontainers.image.source="https://github.com/founden-bot/peoplesearch-python" \
      org.opencontainers.image.url="https://peoplesearch.im/developers?utm_source=docker&utm_medium=image&utm_campaign=peoplesearch-mcp" \
      org.opencontainers.image.licenses="MIT" \
      org.opencontainers.image.version="${VERSION}"

ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 PIP_NO_CACHE_DIR=1 PIP_DISABLE_PIP_VERSION_CHECK=1
RUN pip install "peoplesearch-mcp==${VERSION}" && useradd --create-home --uid 10001 mcp
USER mcp
ENTRYPOINT ["peoplesearch-mcp"]
