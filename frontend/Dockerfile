# Use a lightweight Nginx image
FROM nginx:alpine

# Copy the static frontend file to a template location
COPY index.html /etc/nginx/templates/index.html.template

# Use envsubst to replace the BACKEND_URL placeholder in index.html at container start
# Nginx's official image supports envsubst in /etc/nginx/templates/ out of the box
# But for single files, we can also use a custom command
ENV BACKEND_URL=https://github-card-backend-721865937631.us-central1.run.app
#http://localhost:8080

# Command to replace variables and then start Nginx
# We also use sed to change the default Nginx port to the $PORT environment variable expected by Cloud Run
CMD ["/bin/sh", "-c", "envsubst '${BACKEND_URL}' < /etc/nginx/templates/index.html.template > /usr/share/nginx/html/index.html && sed -i -e 's/listen.*/listen '${PORT:-8080}';/' /etc/nginx/conf.d/default.conf && nginx -g 'daemon off;'"]

# Expose Cloud Run default port
EXPOSE 8080
