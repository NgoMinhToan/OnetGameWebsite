FROM python:3.13-alpine AS build
WORKDIR /w
COPY tools/ tools/
COPY src/ src/
COPY site/ site/
ARG PARTIAL=
RUN PARTIAL=$PARTIAL python3 tools/build.py

FROM nginx:1.29-alpine
COPY nginx.conf /etc/nginx/conf.d/default.conf
COPY --from=build /w/dist-conf/lang-map.conf /etc/nginx/conf.d/00-lang-map.conf
COPY --from=build /w/dist/ /usr/share/nginx/html/
HEALTHCHECK --interval=30s --timeout=3s CMD wget -qO- http://127.0.0.1/healthz || exit 1
