# Práctica Servidores web - 1º trimestre

Servidor web interno para un instituto, montado en una máquina virtual VirtualBox con Ubuntu 26.04 LTS.

| Dominio | Servidor | Contenido |
| :--- | :--- | :--- |
| `centro.intranet` | Apache (80) | WordPress y AWStats |
| `departamentos.centro.intranet` | Apache (80) | Aplicación Python (WSGI) con autenticación |
| `servidor2.centro.intranet` | nginx (8080) | PHP y phpMyAdmin |

Los ficheros de configuración están en [`config/`](config/) y la aplicación en [`app/`](app/).

## 0. Preparación de la máquina

Se parte de una máquina virtual nueva con Ubuntu 26.04 LTS.

```bash
sudo -v
```

## 1. Apache y los dominios en el archivo hosts

Se instala Apache, el servidor web principal.

```bash
sudo apt update
sudo apt install -y apache2 curl
apache2 -v
systemctl status apache2 --no-pager | head -5
```

![Versión de Apache y servicio activo](capturas/01_apache.png)

`/etc/hosts` hace de DNS local: los tres nombres apuntan a la propia máquina.

```bash
echo "127.0.0.1 centro.intranet departamentos.centro.intranet servidor2.centro.intranet" | sudo tee -a /etc/hosts
getent hosts centro.intranet departamentos.centro.intranet servidor2.centro.intranet
```

![Los tres dominios resolviendo a 127.0.0.1](capturas/02_hosts.png)

## 2. Módulos para PHP y MySQL

`libapache2-mod-php` hace que Apache ejecute PHP y `php-mysql` permite conectar con MySQL.

```bash
sudo apt install -y php libapache2-mod-php php-mysql mysql-server
sudo apache2ctl -M | grep php
php -m | grep -E 'mysqli|pdo_mysql'
```

![Módulo php cargado en Apache y extensiones mysqli y pdo_mysql](capturas/03_modulos_php_mysql.png)

## 3. Instalación y configuración de WordPress

La contraseña se pide por teclado para que no quede escrita en la documentación.

```bash
read -rsp "Contraseña para la base de datos: " DBPASS; echo
```

Base de datos y usuario propios para WordPress.

```bash
sudo mysql <<EOF
CREATE DATABASE IF NOT EXISTS wp_centro CHARACTER SET utf8mb4;
CREATE USER IF NOT EXISTS 'wpuser'@'localhost' IDENTIFIED BY '$DBPASS';
ALTER USER 'wpuser'@'localhost' IDENTIFIED BY '$DBPASS';
GRANT ALL PRIVILEGES ON wp_centro.* TO 'wpuser'@'localhost';
EOF
sudo mysql -e "SHOW DATABASES; SHOW GRANTS FOR 'wpuser'@'localhost';"
```

![La base de datos wp_centro y los permisos de wpuser](capturas/04_base_datos.png)

Se descarga WordPress en español en la carpeta del primer dominio.

```bash
cd /tmp
curl -LO https://es.wordpress.org/latest-es_ES.tar.gz
sudo mkdir -p /var/www/centro.intranet
sudo tar xzf latest-es_ES.tar.gz -C /var/www/centro.intranet --strip-components=1
sudo chown -R www-data:www-data /var/www/centro.intranet
cd ~
ls /var/www/centro.intranet
```

![Ficheros de WordPress en /var/www/centro.intranet](capturas/05_wordpress_descargado.png)

Virtual Host de `centro.intranet`.

```bash
sudo tee /etc/apache2/sites-available/centro.intranet.conf > /dev/null <<'EOF'
<VirtualHost *:80>
    ServerName centro.intranet
    DocumentRoot /var/www/centro.intranet

    <Directory /var/www/centro.intranet>
        AllowOverride All
        Require all granted
    </Directory>

    ErrorLog ${APACHE_LOG_DIR}/centro_error.log
    CustomLog ${APACHE_LOG_DIR}/centro_access.log combined
</VirtualHost>
EOF
```

`mod_rewrite` permite las URL amigables de WordPress.

```bash
sudo a2ensite centro.intranet
sudo a2enmod rewrite
sudo apache2ctl configtest
sudo systemctl restart apache2
```

![Sitio activado y Syntax OK](capturas/06_vhost_centro.png)

Se completa el asistente web de WordPress con la base de datos creada.

En el navegador, `http://centro.intranet`:

![El formulario con los datos de la base de datos, sin la contraseña](capturas/07_wordpress_asistente.png)

Panel de administración.

En el navegador, `http://centro.intranet/wp-admin`:

![Escritorio de administración (wp-admin)](capturas/08_wordpress_panel.png)

WordPress funcionando en `centro.intranet`.

En el navegador, `http://centro.intranet`:

![Portada de WordPress en http://centro.intranet](capturas/09_wordpress_funcionando.png)

## 4. Módulo WSGI para Python

`mod_wsgi` permite que Apache ejecute aplicaciones Python.

```bash
sudo apt install -y libapache2-mod-wsgi-py3
sudo a2enmod wsgi
sudo apache2ctl -M | grep wsgi
```

![wsgi_module cargado](capturas/10_modulo_wsgi.png)

## 5. Aplicación Python de prueba

```bash
sudo mkdir -p /var/www/departamentos
```

La aplicación muestra los departamentos, el usuario identificado y la hora.

```bash
sudo tee /var/www/departamentos/app.wsgi > /dev/null <<'EOF'
import html
import platform
from datetime import datetime

DEPARTAMENTOS = [
    ("Informática", "Aula 12"),
    ("Matemáticas", "Aula 3"),
    ("Lengua", "Aula 7"),
    ("Inglés", "Aula 9"),
]


def application(environ, start_response):
    if environ.get("PATH_INFO", "/") not in ("", "/"):
        start_response("404 Not Found", [("Content-Type", "text/plain; charset=utf-8")])
        return ["Página no encontrada".encode("utf-8")]

    usuario = environ.get("REMOTE_USER", "anónimo")
    filas = "".join(
        f"<tr><td>{html.escape(nombre)}</td><td>{html.escape(aula)}</td></tr>"
        for nombre, aula in DEPARTAMENTOS
    )
    pagina = f"""<!doctype html>
<html lang="es">
<head>
<meta charset="utf-8">
<title>Departamentos</title>
<style>
body {{ font-family: sans-serif; margin: 2em; }}
table {{ border-collapse: collapse; }}
td, th {{ border: 1px solid #999; padding: 6px 14px; }}
</style>
</head>
<body>
<h1>Departamentos del centro</h1>
<table><tr><th>Departamento</th><th>Ubicación</th></tr>{filas}</table>
<p>Usuario identificado: <strong>{html.escape(usuario)}</strong></p>
<p>Python {platform.python_version()} con mod_wsgi - {datetime.now():%d/%m/%Y %H:%M:%S}</p>
</body>
</html>"""
    cuerpo = pagina.encode("utf-8")
    start_response("200 OK", [
        ("Content-Type", "text/html; charset=utf-8"),
        ("Content-Length", str(len(cuerpo))),
    ])
    return [cuerpo]
EOF
```

`WSGIScriptAlias` entrega las peticiones a la aplicación.

```bash
sudo tee /etc/apache2/sites-available/departamentos.centro.intranet.conf > /dev/null <<'EOF'
<VirtualHost *:80>
    ServerName departamentos.centro.intranet

    WSGIDaemonProcess departamentos processes=2 threads=15
    WSGIProcessGroup departamentos
    WSGIScriptAlias / /var/www/departamentos/app.wsgi

    <Directory /var/www/departamentos>
        Require all granted
    </Directory>

    ErrorLog ${APACHE_LOG_DIR}/departamentos_error.log
    CustomLog ${APACHE_LOG_DIR}/departamentos_access.log combined
</VirtualHost>
EOF
```

```bash
sudo a2ensite departamentos.centro.intranet
sudo apache2ctl configtest
sudo systemctl restart apache2
```

![Sitio activado y Syntax OK](capturas/11_app_vhost.png)

La aplicación funcionando antes de protegerla.

En el navegador, `http://departamentos.centro.intranet`:

![La aplicación funcionando, todavía sin contraseña](capturas/12_app_python.png)

## 6. Autenticación en la aplicación Python

`htpasswd` guarda la contraseña cifrada.

```bash
sudo htpasswd -c /etc/apache2/departamentos.htpasswd profesor
```

Autenticación básica sobre la aplicación.

```bash
sudo tee /etc/apache2/sites-available/departamentos.centro.intranet.conf > /dev/null <<'EOF'
<VirtualHost *:80>
    ServerName departamentos.centro.intranet

    WSGIDaemonProcess departamentos processes=2 threads=15
    WSGIProcessGroup departamentos
    WSGIScriptAlias / /var/www/departamentos/app.wsgi

    <Directory /var/www/departamentos>
        AuthType Basic
        AuthName "Departamentos - acceso restringido"
        AuthUserFile /etc/apache2/departamentos.htpasswd
        Require valid-user
    </Directory>

    ErrorLog ${APACHE_LOG_DIR}/departamentos_error.log
    CustomLog ${APACHE_LOG_DIR}/departamentos_access.log combined
</VirtualHost>
EOF
```

```bash
sudo apache2ctl configtest
sudo systemctl reload apache2
curl -I http://departamentos.centro.intranet
```

![Respuesta 401 Unauthorized sin usuario](capturas/13_auth_401.png)

Sin usuario válido no se puede entrar; con él, la aplicación lo reconoce.

En el navegador, `http://departamentos.centro.intranet`:

![Ventana de usuario y contraseña](capturas/14_auth_ventana.png)

![La aplicación mostrando 'Usuario identificado: profesor'](capturas/15_auth_dentro.png)

## 7. AWStats (estadísticas de visitas)

AWStats lee los registros de Apache y genera informes.

```bash
sudo apt install -y awstats
sudo a2enmod cgi
sudo cp /etc/awstats/awstats.conf /etc/awstats/awstats.centro.intranet.conf
sudo sed -i -E \
  -e 's|^LogFile=.*|LogFile="/var/log/apache2/centro_access.log"|' \
  -e 's|^LogFormat=.*|LogFormat=1|' \
  -e 's|^SiteDomain=.*|SiteDomain="centro.intranet"|' \
  -e 's|^HostAliases=.*|HostAliases="localhost 127.0.0.1 centro.intranet"|' \
  /etc/awstats/awstats.centro.intranet.conf
grep -E '^(LogFile|LogFormat|SiteDomain|HostAliases)=' /etc/awstats/awstats.centro.intranet.conf
```

![Las cuatro líneas modificadas](capturas/16_awstats_config.png)

```bash
sudo tee /etc/apache2/conf-available/awstats-intranet.conf > /dev/null <<'EOF'
Alias /awstats-icon/ /usr/share/awstats/icon/

<Directory /usr/share/awstats/icon>
    Require all granted
</Directory>
EOF
```

Las estadísticas se actualizan solas cada 10 minutos.

```bash
sudo a2enconf awstats-intranet
sudo systemctl restart apache2
echo '*/10 * * * * root /usr/lib/cgi-bin/awstats.pl -config=centro.intranet -update >/dev/null' | sudo tee /etc/cron.d/awstats-centro
```

Se procesan las visitas registradas.

```bash
sudo /usr/lib/cgi-bin/awstats.pl -config=centro.intranet -update
```

![Resultado de la actualización de estadísticas](capturas/17_awstats_update.png)

Informe de AWStats.

En el navegador, `http://centro.intranet/cgi-bin/awstats.pl?config=centro.intranet`:

![Informe de AWStats con visitas](capturas/18_awstats_informe.png)

## 8. Segundo servidor: nginx en el puerto 8080 con PHP y phpMyAdmin

nginx envía los ficheros `.php` a `php-fpm`, que los ejecuta.

```bash
sudo apt install -y nginx php-fpm
```

Al instalarse, nginx intenta usar el puerto 80, que ya ocupa Apache, y su primer arranque falla (`Address already in use`). Es lo esperado: se quita el sitio por defecto y se publica en el 8080.

```bash
sudo rm -f /etc/nginx/sites-enabled/default
sudo mkdir -p /var/www/servidor2
```

```bash
sudo tee /var/www/servidor2/index.php > /dev/null <<'EOF'
<?php
echo "<h1>servidor2.centro.intranet (nginx)</h1>";
echo "<p>PHP " . phpversion() . " - " . $_SERVER["SERVER_SOFTWARE"] . "</p>";
EOF
```

Sitio de nginx en el puerto 8080 con PHP.

```bash
sudo tee /etc/nginx/sites-available/servidor2.centro.intranet > /dev/null <<'EOF'
server {
    listen 8080;
    server_name servidor2.centro.intranet;
    root /var/www/servidor2;
    index index.php index.html;

    location / {
        try_files $uri $uri/ =404;
    }

    location ~ \.php$ {
        include snippets/fastcgi-php.conf;
        fastcgi_pass unix:/run/php/php-fpm.sock;
    }

    location ~ /\.ht {
        deny all;
    }
}
EOF
```

```bash
sudo ln -sf /etc/nginx/sites-available/servidor2.centro.intranet /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl restart nginx
sudo ss -tlnp | grep -E ':(80|8080) '
```

![Apache en el puerto 80 y nginx en el 8080](capturas/19_nginx_puertos.png)

PHP ejecutándose en nginx.

En el navegador, `http://servidor2.centro.intranet:8080`:

![Página PHP servida por nginx](capturas/20_nginx_php.png)

En el asistente no se selecciona ningún servidor web (se publica en nginx) y se acepta dbconfig-common.

```bash
sudo apt install -y phpmyadmin
```

```bash
sudo ln -sfn /usr/share/phpmyadmin /var/www/servidor2/phpmyadmin
sudo systemctl restart php8.5-fpm
ls -l /var/www/servidor2
```

![Enlace de phpMyAdmin dentro del sitio de nginx](capturas/21_phpmyadmin_enlace.png)

phpMyAdmin mostrando la base de datos de WordPress.

En el navegador, `http://servidor2.centro.intranet:8080/phpmyadmin/`:

![Las tablas de la base de datos wp_centro](capturas/22_phpmyadmin.png)

## 9. Comprobación final

Los tres dominios respondiendo.

```bash
curl -I http://centro.intranet
curl -I http://departamentos.centro.intranet
curl -I http://servidor2.centro.intranet:8080
```

![Las tres respuestas: 200, 401 y 200](capturas/23_comprobacion_final.png)
