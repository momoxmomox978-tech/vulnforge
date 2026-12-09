#!/bin/bash
service mariadb start
sleep 5
mysql < /setup.sql
service ssh start
service apache2 start
tail -f /dev/null