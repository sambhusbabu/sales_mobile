#!/bin/bash

set -eo pipefail

cd ~ || exit

FRAPPE_BRANCH="${FRAPPE_BRANCH:-version-16}"

pip install frappe-bench

[ -d ~/frappe ] || git clone "https://github.com/frappe/frappe" --branch "${FRAPPE_BRANCH}" --depth 1
bench init --skip-assets --frappe-path ~/frappe --python "$(which python)" frappe-bench

mkdir ~/frappe-bench/sites/test_site
cp "${GITHUB_WORKSPACE}/.github/helper/site_config.json" ~/frappe-bench/sites/test_site/site_config.json

mariadb --host 127.0.0.1 --port 3306 -u root -proot -e "SET GLOBAL character_set_server = 'utf8mb4'"
mariadb --host 127.0.0.1 --port 3306 -u root -proot -e "SET GLOBAL collation_server = 'utf8mb4_unicode_ci'"
mariadb --host 127.0.0.1 --port 3306 -u root -proot -e "CREATE USER IF NOT EXISTS 'test_frappe'@'%' IDENTIFIED BY 'test_frappe'"
mariadb --host 127.0.0.1 --port 3306 -u root -proot -e "CREATE DATABASE IF NOT EXISTS test_frappe"
mariadb --host 127.0.0.1 --port 3306 -u root -proot -e "GRANT ALL PRIVILEGES ON \`test_frappe\`.* TO 'test_frappe'@'%'"
mariadb --host 127.0.0.1 --port 3306 -u root -proot -e "FLUSH PRIVILEGES"

cd ~/frappe-bench || exit

sed -i 's/watch:/# watch:/g' Procfile
sed -i 's/schedule:/# schedule:/g' Procfile
sed -i 's/socketio:/# socketio:/g' Procfile
sed -i 's/redis_socketio:/# redis_socketio:/g' Procfile

# CRM and HRMS are required apps. Skip their frontend builds; server tests never load them.
YARN_IGNORE_SCRIPTS=true bench get-app --skip-assets erpnext --branch "${FRAPPE_BRANCH}"
YARN_IGNORE_SCRIPTS=true bench get-app --skip-assets hrms --branch "${FRAPPE_BRANCH}"
YARN_IGNORE_SCRIPTS=true bench get-app --skip-assets crm --branch "${FRAPPE_BRANCH}"
YARN_IGNORE_SCRIPTS=true bench get-app --skip-assets sales_mobile "${GITHUB_WORKSPACE}"

bench setup requirements --dev

CI=Yes bench build --app frappe &
bench --site test_site reinstall --yes

bench --site test_site install-app erpnext
bench --site test_site install-app hrms
bench --site test_site install-app crm
bench --site test_site install-app sales_mobile
