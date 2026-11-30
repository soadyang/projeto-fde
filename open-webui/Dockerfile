FROM node:22-alpine3.20 AS build
WORKDIR /app
RUN apk add --no-cache git
COPY package.json package-lock.json ./
RUN ONNXRUNTIME_NODE_INSTALL_CUDA=skip npm ci --force
COPY . .
RUN npm run build

FROM ghcr.io/open-webui/open-webui@sha256:ff7f7cbb4545aacec2c22d085b2bc406b299c119bd98747421124a1a6c03795f
COPY --from=build /app/build /app/build
