FROM ubuntu:20.04
ENV DEBIAN_FRONTEND=noninteractive

RUN apt-get update && apt-get install -y \
    apache2 \
    php \
    libapache2-mod-php \
    php-mysql \
    mariadb-server \
    openssh-server \
    sudo \
    && rm -rf /var/lib/apt/lists/*

# SSH Misconfiguration
RUN useradd -m -s /bin/bash admin \
    && echo "admin:password123" | chpasswd \
    && mkdir -p /var/run/sshd \
    && sed -i 's/#PasswordAuthentication yes/PasswordAuthentication yes/' /etc/ssh/sshd_config

# Sudo Misconfiguration
RUN echo "admin ALL=(ALL) NOPASSWD:ALL" >> /etc/sudoers

# Web root & Apache config
COPY www/ /var/www/html/
RUN rm -f /var/www/html/index.html && \
    echo "DirectoryIndex index.php index.html" >> /etc/apache2/apache2.conf && \
    chown -R www-data:www-data /var/www/html

# Flags
RUN echo "VF{easy_b01_ssh_weak_b3d1}" > /root/flag.txt && chmod 600 /root/flag.txt
RUN echo "VF{easy_b01_backup_exposed_a7f2}" > /var/www/html/backup/config.bak

# Setup DB
COPY setup.sql /setup.sql

# Entrypoint
RUN echo '#!/bin/bash' > /entrypoint.sh && \
    echo 'service mariadb start' >> /entrypoint.sh && \
    echo 'sleep 5' >> /entrypoint.sh && \
    echo 'mysql < /setup.sql' >> /entrypoint.sh && \
    echo 'service ssh start' >> /entrypoint.sh && \
    echo 'service apache2 start' >> /entrypoint.sh && \
    echo 'tail -f /dev/null' >> /entrypoint.sh && \
    chmod +x /entrypoint.sh

EXPOSE 22 80
ENTRYPOINT ["/entrypoint.sh"]