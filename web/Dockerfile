FROM node:24-alpine AS build
RUN npm install -g pnpm@10.34.9
WORKDIR /app
COPY package.json pnpm-lock.yaml ./
RUN pnpm install --frozen-lockfile
COPY . .
# Contato e Pix do rodapé entram no build; vazios, o rodapé não os mostra.
ARG VITE_EMAIL_CONTATO=""
ARG VITE_CHAVE_PIX=""
ENV VITE_EMAIL_CONTATO=$VITE_EMAIL_CONTATO VITE_CHAVE_PIX=$VITE_CHAVE_PIX
RUN pnpm build

FROM nginx:1.29-alpine
COPY nginx.conf /etc/nginx/conf.d/default.conf
COPY --from=build /app/dist /usr/share/nginx/html
