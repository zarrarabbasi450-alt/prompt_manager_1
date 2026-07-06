FROM node:20-slim AS build

WORKDIR /app

COPY package.json package-lock.json ./
RUN npm ci

COPY index.html vite.config.js ./
COPY public ./public
COPY src ./src

# Empty URLs make the browser use this container's same-origin reverse proxy.
ARG VITE_PROMPT_SERVICE_URL=
ARG VITE_REVIEW_SERVICE_URL=
ARG VITE_FILE_SERVICE_URL=
ENV VITE_PROMPT_SERVICE_URL=${VITE_PROMPT_SERVICE_URL} \
    VITE_REVIEW_SERVICE_URL=${VITE_REVIEW_SERVICE_URL} \
    VITE_FILE_SERVICE_URL=${VITE_FILE_SERVICE_URL}

RUN npm run build

FROM nginx:1.27-alpine

COPY nginx.conf /etc/nginx/conf.d/default.conf
COPY --from=build /app/dist /usr/share/nginx/html

EXPOSE 5173

CMD ["nginx", "-g", "daemon off;"]
