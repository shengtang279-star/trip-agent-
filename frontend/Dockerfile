FROM node:22-alpine AS build

WORKDIR /app

ARG VITE_API_BASE_URL=/api
ARG VITE_AMAP_WEB_JS_KEY=
ENV VITE_API_BASE_URL=$VITE_API_BASE_URL
ENV VITE_AMAP_WEB_JS_KEY=$VITE_AMAP_WEB_JS_KEY

COPY package*.json ./
RUN npm ci

COPY . .
RUN npm run build

FROM nginx:1.27-alpine

COPY --from=build /app/dist /usr/share/nginx/html
COPY nginx.conf /etc/nginx/conf.d/default.conf

EXPOSE 80
