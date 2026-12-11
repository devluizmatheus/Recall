# Etapa 1: compila o React
FROM node:22-alpine AS build
WORKDIR /app

COPY package.json package-lock.json ./
RUN npm ci

COPY . .
# O front chama "/api/...", e o Nginx repassa para o backend
ENV VITE_API_URL=/api
RUN npm run build

# Etapa 2: só os arquivos prontos, servidos pelo Nginx
FROM nginx:alpine
COPY nginx.conf /etc/nginx/conf.d/default.conf
COPY --from=build /app/dist /usr/share/nginx/html
EXPOSE 80