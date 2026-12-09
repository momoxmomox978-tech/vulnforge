FROM ubuntu:22.04
ENV DEBIAN_FRONTEND=noninteractive

RUN apt-get update && apt-get install -y \
    apache2 php libapache2-mod-php php-mysql mariadb-server openssh-server sudo \
    && rm -rf /var/lib/apt/lists/*

RUN useradd -m -s /bin/bash admin \
    && echo "admin:password123" | chpasswd \
    && mkdir -p /var/run/sshd \
    && echo "PasswordAuthentication yes" >> /etc/ssh/sshd_config
RUN echo "admin ALL=(ALL) NOPASSWD:ALL" >> /etc/sudoers

COPY www/ /var/www/html/
RUN rm -f /var/www/html/index.html && \
    echo "DirectoryIndex index.php index.html" >> /etc/apache2/apache2.conf && \
    chown -R www-data:www-data /var/www/html

RUN echo "VF{easy_b01_ssh_weak_b3d1}" > /root/flag.txt && chmod 600 /root/flag.txt

COPY setup.sql /setup.sql
COPY entrypoint.sh /entrypoint.sh
RUN chmod +x /entrypoint.sh

EXPOSE 22 80
ENTRYPOINT ["/entrypoint.sh"]