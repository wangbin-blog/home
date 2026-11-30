# 构建应用
FROM node:18 AS builder
WORKDIR /app
COPY package*.json ./
RUN npm ci
COPY . .
RUN if [ ! -e ".env" ]; then cp .env.example .env; fi
RUN npm run build

# 最小化镜像
FROM node:18-alpine
WORKDIR /app
COPY --from=builder /app/dist ./dist
RUN npm install -g http-server@14.1.1

EXPOSE 12445
CMD ["http-server", "dist", "-p", "12445"]
