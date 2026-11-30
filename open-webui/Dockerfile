FROM node:22-alpine3.20 AS build
WORKDIR /app
RUN apk add --no-cache git
COPY package.json package-lock.json ./
RUN ONNXRUNTIME_NODE_INSTALL_CUDA=skip npm ci --force
COPY . .
# shortcut: the upstream script asks for 12GB, raise the cap if vite runs out of memory
RUN npm pkg set scripts.build="npm run pyodide:fetch && node --max-old-space-size=4096 node_modules/vite/bin/vite.js build" && npm run build

FROM ghcr.io/open-webui/open-webui@sha256:ff7f7cbb4545aacec2c22d085b2bc406b299c119bd98747421124a1a6c03795f
COPY --from=build /app/build /app/build
