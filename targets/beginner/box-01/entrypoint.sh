#!/bin/bash
set -e

# Create the root flag at container start so it is not baked into an image layer.
umask 077
printf '%s\n' "VF{easy_b01_ssh_weak_b3d1}" > /root/flag.txt
chmod 600 /root/flag.txt

# Ubuntu 20.04 exposes the MariaDB init script as "mysql".
service mysql start

# Wait for MariaDB to become ready (up to 30 seconds)
for i in {1..30}; do
    if mysqladmin --protocol=socket ping --silent; then
        echo "MariaDB is ready!"
        break
    fi
    if [ "$i" -eq 30 ]; then
        echo "MariaDB did not become ready within 30 seconds." >&2
        exit 1
    fi
    echo "Waiting for MariaDB..."
    sleep 1
done

# Import the database
mysql --protocol=socket < /setup.sql

# Start SSH and Apache
service ssh start
service apache2 start

# Keep container running
exec tail -f /dev/null
