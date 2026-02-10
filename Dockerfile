# Use a lightweight Nginx image
FROM nginx:alpine

# Copy custom Nginx configuration
COPY nginx.conf /etc/nginx/conf.d/default.conf

# Copy the static website files to the Nginx document root
COPY public /usr/share/nginx/html

# Expose ports 80, 8080, 3000
EXPOSE 80 8080 3000

# Start Nginx
CMD ["nginx", "-g", "daemon off;"]
