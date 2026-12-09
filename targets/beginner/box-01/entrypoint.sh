#!/bin/bash
set -e

# Start MariaDB service
service mariadb start

# Wait for MariaDB to be fully ready (up to 30 seconds)
for i in {1..30}; do
    if mysqladmin ping -h "localhost" --silent; then
        echo "MariaDB is ready!"
        break
    fi
    echo "Waiting for MariaDB..."
    sleep 1
done

# Import the database
mysql < /setup.sql

# Start SSH and Apache
service ssh start
service apache2 start

# Keep container running
tail -f /dev/null