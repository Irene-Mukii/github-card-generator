# Use a lightweight Nginx image
FROM nginx:alpine

# Copy the static frontend file to a template location
COPY index.html /etc/nginx/templates/index.html.template

# Use envsubst to replace the BACKEND_URL placeholder in index.html at container start
# Nginx's official image supports envsubst in /etc/nginx/templates/ out of the box
# But for single files, we can also use a custom command
ENV BACKEND_URL=http://localhost:8080

# Command to replace variables and then start Nginx
CMD ["/bin/sh", "-c", "envsubst '${BACKEND_URL}' < /etc/nginx/templates/index.html.template > /usr/share/nginx/html/index.html && nginx -g 'daemon off;'"]

# Expose port 80
EXPOSE 80
