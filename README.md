# Guía para máquina nueva, con las capturas marcadas

37 bloques, en orden. Antes del bloque 1, haz una instantánea.

- **TERMINAL:** copia el cuadro, pega con **Ctrl+Mayús+V** y pulsa Intro.
- **NAVEGADOR:** no es un comando. Se escribe en la barra de direcciones de Firefox, dentro de la máquina.
- **📸** = captura. Pulsa **Alt Gr + E** (en tu VirtualBox la tecla es la Alt de la derecha), guárdala en una carpeta `capturas` con el nombre exacto. Son 23.
- Si no pasa nada al pulsarlo, busca la captura de pantalla en el menú **Ver** de VirtualBox.

---

## 0. Preparación de la máquina

### 1. TERMINAL: Permiso de administrador

```bash
sudo -v
```

**Debes ver:** Pide tu contraseña y vuelve al símbolo `$`.

---

## 1. Apache y los dominios en el archivo hosts

### 2. TERMINAL: Instalar Apache

```bash
sudo apt update
sudo apt install -y apache2 curl
apache2 -v
systemctl status apache2 --no-pager | head -5
```

**Debes ver:** `active (running)` en verde.

> 📸 **HAZ CAPTURA AHORA (Alt Gr + E)** y guárdala como `01_apache.png`
> Que se vea: Versión de Apache y servicio activo.

> Si dice que no puede bloquear (`lock`), la máquina se está actualizando sola: espera 2 minutos y repite.

### 3. TERMINAL: Dominios en el archivo hosts

```bash
echo "127.0.0.1 centro.intranet departamentos.centro.intranet servidor2.centro.intranet" | sudo tee -a /etc/hosts
getent hosts centro.intranet departamentos.centro.intranet servidor2.centro.intranet
```

**Debes ver:** Tres líneas con `127.0.0.1`.

> 📸 **HAZ CAPTURA AHORA (Alt Gr + E)** y guárdala como `02_hosts.png`
> Que se vea: Los tres dominios resolviendo a 127.0.0.1.

---

## 2. Módulos para PHP y MySQL

### 4. TERMINAL: Módulos de PHP y MySQL

```bash
sudo apt install -y php libapache2-mod-php php-mysql mysql-server
sudo apache2ctl -M | grep php
php -m | grep -E 'mysqli|pdo_mysql'
```

**Debes ver:** `php_module`, `mysqli` y `pdo_mysql`.

> 📸 **HAZ CAPTURA AHORA (Alt Gr + E)** y guárdala como `03_modulos_php_mysql.png`
> Que se vea: Módulo php cargado en Apache y extensiones mysqli y pdo_mysql.

---

## 3. Instalación y configuración de WordPress

### 5. TERMINAL: Pedir la contraseña de la base de datos

```bash
read -rsp "Contraseña para la base de datos: " DBPASS; echo
```

**Debes ver:** No se ve nada al teclear. Letras y números, y pulsa Intro. **No la dejes vacía.**

### 6. TERMINAL: Crear la base de datos

```bash
sudo mysql <<EOF
CREATE DATABASE IF NOT EXISTS wp_centro CHARACTER SET utf8mb4;
CREATE USER IF NOT EXISTS 'wpuser'@'localhost' IDENTIFIED BY '$DBPASS';
ALTER USER 'wpuser'@'localhost' IDENTIFIED BY '$DBPASS';
GRANT ALL PRIVILEGES ON wp_centro.* TO 'wpuser'@'localhost';
EOF
sudo mysql -e "SHOW DATABASES; SHOW GRANTS FOR 'wpuser'@'localhost';"
```

**Debes ver:** La tabla con `wp_centro` y los permisos de `wpuser`.

> 📸 **HAZ CAPTURA AHORA (Alt Gr + E)** y guárdala como `04_base_datos.png`
> Que se vea: La base de datos wp_centro y los permisos de wpuser.

### 7. TERMINAL: Descargar WordPress

```bash
cd /tmp
curl -LO https://es.wordpress.org/latest-es_ES.tar.gz
sudo mkdir -p /var/www/centro.intranet
sudo tar xzf latest-es_ES.tar.gz -C /var/www/centro.intranet --strip-components=1
sudo chown -R www-data:www-data /var/www/centro.intranet
cd ~
ls /var/www/centro.intranet
```

**Debes ver:** Ficheros `wp-admin`, `wp-content`...

> 📸 **HAZ CAPTURA AHORA (Alt Gr + E)** y guárdala como `05_wordpress_descargado.png`
> Que se vea: Ficheros de WordPress en /var/www/centro.intranet.

### 8. TERMINAL: Fichero del sitio centro.intranet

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

**Debes ver:** Vuelve al `$` sin errores.

### 9. TERMINAL: Activar el sitio

```bash
sudo a2ensite centro.intranet
sudo a2enmod rewrite
sudo apache2ctl configtest
sudo systemctl restart apache2
```

**Debes ver:** `Syntax OK`.

> 📸 **HAZ CAPTURA AHORA (Alt Gr + E)** y guárdala como `06_vhost_centro.png`
> Que se vea: Sitio activado y Syntax OK.

### 10. 🌐 NAVEGADOR: Asistente de WordPress

Escribe en Firefox: **http://centro.intranet**

1. Pulsa el botón para empezar.
2. Rellena: base de datos `wp_centro`, usuario `wpuser`, servidor `localhost`, prefijo `wp_`. La contraseña todavía no.

> 📸 **HAZ CAPTURA AHORA (Alt Gr + E)** y guárdala como `07_wordpress_asistente.png`
> Que se vea: El formulario con los datos de la base de datos, sin la contraseña.

3. Escribe la contraseña del bloque 5 y envía el formulario.
4. Pulsa el botón para realizar la instalación.
5. Título: `Intranet del instituto`. Usuario: `dario`. Contraseña: invéntate una (si dice que es débil, marca la casilla). Correo: `dario@centro.intranet`.
6. Pulsa **Instalar WordPress**.

### 11. 🌐 NAVEGADOR: Escritorio de WordPress

Escribe en Firefox: **http://centro.intranet/wp-admin**

1. Entra con `dario` y su contraseña de WordPress.

> 📸 **HAZ CAPTURA AHORA (Alt Gr + E)** y guárdala como `08_wordpress_panel.png`
> Que se vea: Escritorio de administración (wp-admin).


### 12. 🌐 NAVEGADOR: Portada de WordPress

Escribe en Firefox: **http://centro.intranet**

1. Espera a que cargue la portada.

> 📸 **HAZ CAPTURA AHORA (Alt Gr + E)** y guárdala como `09_wordpress_funcionando.png`
> Que se vea: Portada de WordPress en http://centro.intranet.

2. Entra en la entrada **¡Hola, mundo!**, vuelve atrás y recarga 3 o 4 veces (sirve para las estadísticas).

---

## 4. Módulo WSGI para Python

### 13. TERMINAL: Módulo WSGI

```bash
sudo apt install -y libapache2-mod-wsgi-py3
sudo a2enmod wsgi
sudo apache2ctl -M | grep wsgi
```

**Debes ver:** `wsgi_module`.

> 📸 **HAZ CAPTURA AHORA (Alt Gr + E)** y guárdala como `10_modulo_wsgi.png`
> Que se vea: wsgi_module cargado.

---

## 5. Aplicación Python de prueba

### 14. TERMINAL: Carpeta de la aplicación

```bash
sudo mkdir -p /var/www/departamentos
```

**Debes ver:** Vuelve al `$`.

### 15. TERMINAL: Código de la aplicación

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

**Debes ver:** Vuelve al `$`.

### 16. TERMINAL: Fichero del sitio departamentos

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

**Debes ver:** Vuelve al `$`.

### 17. TERMINAL: Activar el sitio

```bash
sudo a2ensite departamentos.centro.intranet
sudo apache2ctl configtest
sudo systemctl restart apache2
```

**Debes ver:** `Syntax OK`.

> 📸 **HAZ CAPTURA AHORA (Alt Gr + E)** y guárdala como `11_app_vhost.png`
> Que se vea: Sitio activado y Syntax OK.

### 18. 🌐 NAVEGADOR: Probar la aplicación sin contraseña

Escribe en Firefox: **http://departamentos.centro.intranet**

1. Recarga una vez para que se vea cambiar la hora.

> 📸 **HAZ CAPTURA AHORA (Alt Gr + E)** y guárdala como `12_app_python.png`
> Que se vea: La aplicación funcionando, todavía sin contraseña.


---

## 6. Autenticación en la aplicación Python

### 19. TERMINAL: Crear el usuario

```bash
sudo htpasswd -c /etc/apache2/departamentos.htpasswd profesor
```

**Debes ver:** Pide la contraseña dos veces y dice `Adding password`.

### 20. TERMINAL: Proteger el sitio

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

**Debes ver:** Vuelve al `$`.

### 21. TERMINAL: Aplicar y comprobar

```bash
sudo apache2ctl configtest
sudo systemctl reload apache2
curl -I http://departamentos.centro.intranet
```

**Debes ver:** `401 Unauthorized`.

> 📸 **HAZ CAPTURA AHORA (Alt Gr + E)** y guárdala como `13_auth_401.png`
> Que se vea: Respuesta 401 Unauthorized sin usuario.

### 22. 🌐 NAVEGADOR: Entrar con contraseña

Escribe en Firefox: **http://departamentos.centro.intranet**

1. Abre una ventana privada (**Ctrl+Mayús+P**) y escribe ahí la dirección.
2. Cuando salga la ventana de usuario y contraseña, no escribas todavía.

> 📸 **HAZ CAPTURA AHORA (Alt Gr + E)** y guárdala como `14_auth_ventana.png`
> Que se vea: Ventana de usuario y contraseña.

3. Pulsa **Cancelar** (sale `Unauthorized`), recarga, escribe `profesor` y su contraseña y acepta.

> 📸 **HAZ CAPTURA AHORA (Alt Gr + E)** y guárdala como `15_auth_dentro.png`
> Que se vea: La aplicación mostrando 'Usuario identificado: profesor'.


> ¿No recuerdas la contraseña de `profesor`? En la terminal: `sudo htpasswd /etc/apache2/departamentos.htpasswd profesor` (sin `-c`).

---

## 7. AWStats (estadísticas de visitas)

### 23. TERMINAL: Instalar y configurar AWStats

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

**Debes ver:** Las cuatro líneas cambiadas.

> 📸 **HAZ CAPTURA AHORA (Alt Gr + E)** y guárdala como `16_awstats_config.png`
> Que se vea: Las cuatro líneas modificadas.

### 24. TERMINAL: Fichero de los iconos

```bash
sudo tee /etc/apache2/conf-available/awstats-intranet.conf > /dev/null <<'EOF'
Alias /awstats-icon/ /usr/share/awstats/icon/

<Directory /usr/share/awstats/icon>
    Require all granted
</Directory>
EOF
```

**Debes ver:** Vuelve al `$`.

### 25. TERMINAL: Activar y programar

```bash
sudo a2enconf awstats-intranet
sudo systemctl restart apache2
echo '*/10 * * * * root /usr/lib/cgi-bin/awstats.pl -config=centro.intranet -update >/dev/null' | sudo tee /etc/cron.d/awstats-centro
```

**Debes ver:** La línea que empieza por `*/10`.

### 26. TERMINAL: Generar las estadísticas

```bash
sudo /usr/lib/cgi-bin/awstats.pl -config=centro.intranet -update
```

**Debes ver:** `New qualified records` con un número **mayor que 0**. Si sale 0, visita antes la portada de WordPress.

> 📸 **HAZ CAPTURA AHORA (Alt Gr + E)** y guárdala como `17_awstats_update.png`
> Que se vea: Resultado de la actualización de estadísticas.

### 27. 🌐 NAVEGADOR: Ver el informe

Escribe en Firefox: **http://centro.intranet/cgi-bin/awstats.pl?config=centro.intranet**

1. Baja despacio por el informe.

> 📸 **HAZ CAPTURA AHORA (Alt Gr + E)** y guárdala como `18_awstats_informe.png`
> Que se vea: Informe de AWStats con visitas.


---

## 8. Segundo servidor: nginx en el puerto 8080 con PHP y phpMyAdmin

### 28. TERMINAL: Instalar nginx y PHP-FPM

```bash
sudo apt install -y nginx php-fpm
```

**Debes ver:** Un error en rojo diciendo que nginx no arranca. **Es normal**: el puerto 80 es de Apache.

### 29. TERMINAL: Preparar la carpeta

```bash
sudo rm -f /etc/nginx/sites-enabled/default
sudo mkdir -p /var/www/servidor2
```

**Debes ver:** Vuelve al `$`.

### 30. TERMINAL: Página PHP de prueba

```bash
sudo tee /var/www/servidor2/index.php > /dev/null <<'EOF'
<?php
echo "<h1>servidor2.centro.intranet (nginx)</h1>";
echo "<p>PHP " . phpversion() . " - " . $_SERVER["SERVER_SOFTWARE"] . "</p>";
EOF
```

**Debes ver:** Vuelve al `$`.

### 31. TERMINAL: Fichero del sitio en el 8080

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

**Debes ver:** Vuelve al `$`.

### 32. TERMINAL: Activar nginx

```bash
sudo ln -sf /etc/nginx/sites-available/servidor2.centro.intranet /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl restart nginx
sudo ss -tlnp | grep -E ':(80|8080) '
```

**Debes ver:** Apache en el 80 y nginx en el 8080.

> 📸 **HAZ CAPTURA AHORA (Alt Gr + E)** y guárdala como `19_nginx_puertos.png`
> Que se vea: Apache en el puerto 80 y nginx en el 8080.

### 33. 🌐 NAVEGADOR: Página PHP en nginx

Escribe en Firefox: **http://servidor2.centro.intranet:8080**


> 📸 **HAZ CAPTURA AHORA (Alt Gr + E)** y guárdala como `20_nginx_php.png`
> Que se vea: Página PHP servida por nginx.


### 34. TERMINAL: Instalar phpMyAdmin

```bash
sudo apt install -y phpmyadmin
```

**Debes ver:** Pantallas azules: en la de servidor web **no marques ninguno** (Tab e Intro); dbconfig-common **Sí**; contraseña en blanco.

### 35. TERMINAL: Publicarlo en nginx

```bash
sudo ln -sfn /usr/share/phpmyadmin /var/www/servidor2/phpmyadmin
sudo systemctl restart php8.5-fpm
ls -l /var/www/servidor2
```

**Debes ver:** El enlace `phpmyadmin -> /usr/share/phpmyadmin`.

> 📸 **HAZ CAPTURA AHORA (Alt Gr + E)** y guárdala como `21_phpmyadmin_enlace.png`
> Que se vea: Enlace de phpMyAdmin dentro del sitio de nginx.

### 36. 🌐 NAVEGADOR: Entrar en phpMyAdmin

Escribe en Firefox: **http://servidor2.centro.intranet:8080/phpmyadmin/**

1. Usuario `wpuser` y la contraseña del bloque 5.
2. A la izquierda, pulsa en la base de datos **wp_centro**.

> 📸 **HAZ CAPTURA AHORA (Alt Gr + E)** y guárdala como `22_phpmyadmin.png`
> Que se vea: Las tablas de la base de datos wp_centro.


---

## 9. Comprobación final

### 37. TERMINAL: Comprobación final

```bash
clear
curl -I http://centro.intranet
curl -I http://departamentos.centro.intranet
curl -I http://servidor2.centro.intranet:8080
```

**Debes ver:** `200`, `401` y `200`. Si el primero sale `302` con `setup-config.php`, falta terminar el asistente de WordPress.

> 📸 **HAZ CAPTURA AHORA (Alt Gr + E)** y guárdala como `23_comprobacion_final.png`
> Que se vea: Las tres respuestas: 200, 401 y 200.

---

## Repaso: las 23 capturas

- [ ] `01_apache.png` (bloque 2)
- [ ] `02_hosts.png` (bloque 3)
- [ ] `03_modulos_php_mysql.png` (bloque 4)
- [ ] `04_base_datos.png` (bloque 6)
- [ ] `05_wordpress_descargado.png` (bloque 7)
- [ ] `06_vhost_centro.png` (bloque 9)
- [ ] `07_wordpress_asistente.png` (bloque 10)
- [ ] `08_wordpress_panel.png` (bloque 11)
- [ ] `09_wordpress_funcionando.png` (bloque 12)
- [ ] `10_modulo_wsgi.png` (bloque 13)
- [ ] `11_app_vhost.png` (bloque 17)
- [ ] `12_app_python.png` (bloque 18)
- [ ] `13_auth_401.png` (bloque 21)
- [ ] `14_auth_ventana.png` (bloque 22)
- [ ] `15_auth_dentro.png` (bloque 22)
- [ ] `16_awstats_config.png` (bloque 23)
- [ ] `17_awstats_update.png` (bloque 26)
- [ ] `18_awstats_informe.png` (bloque 27)
- [ ] `19_nginx_puertos.png` (bloque 32)
- [ ] `20_nginx_php.png` (bloque 33)
- [ ] `21_phpmyadmin_enlace.png` (bloque 35)
- [ ] `22_phpmyadmin.png` (bloque 36)
- [ ] `23_comprobacion_final.png` (bloque 37)
