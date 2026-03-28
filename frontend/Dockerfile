# Nginx 静态文件服务
FROM nginx:alpine

# 复制自定义 nginx 配置
COPY nginx.conf /etc/nginx/conf.d/default.conf

# 复制前端文件
COPY . /usr/share/nginx/html

EXPOSE 80
