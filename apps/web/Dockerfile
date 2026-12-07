# syntax=docker/dockerfile:1
# Web image (WBS 1.1.2). Build context is the repo root (pnpm workspace):
#   docker build -f apps/web/Dockerfile .    (or `docker compose build web`)

FROM node:22-alpine AS base
ENV PNPM_HOME=/pnpm PATH=/pnpm:$PATH NEXT_TELEMETRY_DISABLED=1
RUN npm install -g pnpm@12.25.1

FROM base AS deps
WORKDIR /repo
COPY package.json pnpm-lock.yaml pnpm-workspace.yaml ./
COPY apps/web/package.json apps/web/
RUN pnpm install --frozen-lockfile --filter @talia/web

FROM deps AS build
COPY apps/web apps/web
# Public config only; inlined at build time. Never pass secrets here.
ARG NEXT_PUBLIC_API_BASE_URL=http://localhost:8000
ARG NEXT_PUBLIC_DATA_SOURCE=mock
# Per-module override (Q07). Defaults to the value above, never empty: discovery reads empty as mock.
ARG NEXT_PUBLIC_DATA_SOURCE_PLATFORM=$NEXT_PUBLIC_DATA_SOURCE
ARG NEXT_PUBLIC_DATA_SOURCE_DISCOVERY=$NEXT_PUBLIC_DATA_SOURCE
ARG NEXT_PUBLIC_DATA_SOURCE_DATA=$NEXT_PUBLIC_DATA_SOURCE
ARG NEXT_PUBLIC_DATA_SOURCE_WMW=$NEXT_PUBLIC_DATA_SOURCE
ENV NEXT_PUBLIC_API_BASE_URL=$NEXT_PUBLIC_API_BASE_URL \
    NEXT_PUBLIC_DATA_SOURCE=$NEXT_PUBLIC_DATA_SOURCE \
    NEXT_PUBLIC_DATA_SOURCE_PLATFORM=$NEXT_PUBLIC_DATA_SOURCE_PLATFORM \
    NEXT_PUBLIC_DATA_SOURCE_DISCOVERY=$NEXT_PUBLIC_DATA_SOURCE_DISCOVERY \
    NEXT_PUBLIC_DATA_SOURCE_DATA=$NEXT_PUBLIC_DATA_SOURCE_DATA \
    NEXT_PUBLIC_DATA_SOURCE_WMW=$NEXT_PUBLIC_DATA_SOURCE_WMW \
    NEXT_OUTPUT_STANDALONE=1
RUN pnpm --filter @talia/web build

FROM node:22-alpine AS runtime
WORKDIR /app
ENV NODE_ENV=production NEXT_TELEMETRY_DISABLED=1 PORT=3000 HOSTNAME=0.0.0.0
USER node
COPY --from=build --chown=node:node /repo/apps/web/.next/standalone ./
COPY --from=build --chown=node:node /repo/apps/web/.next/static ./apps/web/.next/static
# Standalone output leaves out public/ (logos, favicon, pattern).
COPY --from=build --chown=node:node /repo/apps/web/public ./apps/web/public
EXPOSE 3000
CMD ["node", "apps/web/server.js"]
