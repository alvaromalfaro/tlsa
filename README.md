# TLSA

TLSA is an interactive Linux administration CLI for provisioning and configuring common network services and local users. It was developed as a final project for the Advanced Vocational Education and Training in Networked Computer Systems Administration (Ciclo Formativo de Grado Superior de Administración de Sistemas Informáticos en Red). It was originally developed in Spanish, so the interface and many prompts are in Spanish, but this README is written in both English and Spanish to make the project easier to understand.

## English

### What it does

TLSA provides a root-only command-line interface to manage:

- DHCP service configuration with ISC DHCP Server
- DNS service configuration with BIND9
- FTP service configuration with vsftpd
- Mail service configuration with Postfix
- Local user creation, update, and deletion

The tool is interactive: you launch a top-level action and then answer prompts to apply configuration changes or user-management operations.

### Main entry points

- [tlsa](tlsa): main CLI entry script
- [caller.py](caller.py): dispatches parsed actions to the service or user layer
- [install.sh](install.sh): helper script to install runtime dependencies

### Requirements

TLSA is intended for Debian-based systems and expects privileged execution.

- Run it as root or with `sudo`
- Python 3
- `pip`
- Python package `validators`
- `accountsservice`
- System tools used by the workflows include `apt-get`, `systemctl`, `useradd`, `usermod`, `userdel`, `passwd`, `gpasswd`, `named-checkconf`, `named-checkzone`, and `vsftpd` / `bind9` / `isc-dhcp-server` / `postfix` packages

### Installation

You can install the basic dependencies with:

```bash
sudo ./install.sh
```

If you prefer to install manually, make sure the dependencies above are available before running the CLI.

### Usage

The CLI requires a single action flag. Services accept one of `dhcp`, `ftp`, `dns`, or `mail`; user commands require a username.

```bash
sudo ./tlsa --help
sudo ./tlsa -si dhcp
sudo ./tlsa -sc dns
sudo ./tlsa -sr mail
sudo ./tlsa -cu alice
sudo ./tlsa -uu alice
sudo ./tlsa -du alice
```

Available options:

- `-si`, `--service-install`: install a service
- `-sc`, `--service-config`: configure a service
- `-sr`, `--service-remove`: remove a service
- `-cu`, `--create-user`: create a user
- `-du`, `--delete-user`: delete a user
- `-uu`, `--update-user`: update a user

### Supported service workflows

#### DHCP

Interactive configuration options include:

- Network interfaces
- Domain name
- DNS servers
- Default lease time
- Maximum lease time
- Authoritative mode
- Subnet creation
- Fixed address reservations

#### DNS

Interactive configuration options include:

- Forwarders
- Zone creation
- NS records
- Host records (A)
- Alias records (CNAME)
- Pointer records (PTR)
- Zone and configuration validation

#### FTP

Interactive configuration options include:

- Listen mode
- Welcome banner
- Anonymous access
- Local user access
- Chroot for local users
- Writable chroot
- Write permissions
- Umask
- Maximum simultaneous connections
- Login timeout
- Idle timeout
- Login attempts
- Transfer limits for local and anonymous users

#### Mail

Interactive configuration options include:

- MyOrigin
- SMTP banner
- MyNetworks
- MyHostname
- Message size limit
- Home mailbox format
- Mailbox size limit
- TLS enable/disable
- TLS certificate path
- TLS key path

### User management

TLSA supports:

- Creating a user with home directory, shell, and password
- Updating home directory, primary group, secondary groups, account lock state, password, or shell
- Deleting a user and its home directory

### Project layout

- [services/](services/): service-specific classes and configuration helpers
- [users/](users/): user-management classes and helpers
- [caller.py](caller.py): route between services and users
- [tlsa](tlsa): command-line entry point
- [install.sh](install.sh): setup helper

### Notes and warnings

- TLSA modifies files under `/etc`, so it should only be used on systems you administer.
- The program assumes the target service is installed before configuration.
- Some workflows are intentionally interactive and may modify live system configuration.
- The repository does not appear to include automated tests.

## Español

### Qué hace

TLSA es una utilidad interactiva de administración para Linux que sirve para configurar servicios de red y gestionar usuarios locales. Fue un proyecto de fin de ciclo realizado en el Ciclo Formativo de Grado Superior de Administración de Sistemas Informáticos en Red. El proyecto se desarrolló originalmente en español, por eso los menús y mensajes del programa están en ese idioma.

### Puntos de entrada principales

- [tlsa](tlsa): script principal de la línea de comandos
- [caller.py](caller.py): enruta las acciones analizadas hacia la capa de servicios o usuarios
- [install.sh](install.sh): script auxiliar para instalar dependencias

### Requisitos

TLSA está pensado para sistemas basados en Debian y necesita permisos elevados.

- Ejecutarlo como root o con `sudo`
- Python 3
- `pip`
- Paquete de Python `validators`
- Paquete del sistema `accountsservice`
- Herramientas del sistema usadas por los flujos: `apt-get`, `systemctl`, `useradd`, `usermod`, `userdel`, `passwd`, `gpasswd`, `named-checkconf`, `named-checkzone` y los paquetes `vsftpd`, `bind9`, `isc-dhcp-server` y `postfix`

### Instalación

Puedes instalar las dependencias básicas con:

```bash
sudo ./install.sh
```

Si prefieres una instalación manual, asegúrate de tener disponibles las dependencias anteriores antes de ejecutar el programa.

### Uso

La CLI requiere una sola bandera de acción. Los servicios aceptan `dhcp`, `ftp`, `dns` o `mail`; las acciones de usuario requieren un nombre de usuario.

```bash
sudo ./tlsa --help
sudo ./tlsa -si dhcp
sudo ./tlsa -sc dns
sudo ./tlsa -sr mail
sudo ./tlsa -cu alice
sudo ./tlsa -uu alice
sudo ./tlsa -du alice
```

Opciones disponibles:

- `-si`, `--service-install`: instalar un servicio
- `-sc`, `--service-config`: configurar un servicio
- `-sr`, `--service-remove`: desinstalar un servicio
- `-cu`, `--create-user`: crear un usuario
- `-du`, `--delete-user`: eliminar un usuario
- `-uu`, `--update-user`: actualizar un usuario

### Flujos de servicios

#### DHCP

Opciones interactivas disponibles:

- Interfaces de red
- Nombre de dominio
- Servidores DNS
- Tiempo de concesión por defecto
- Tiempo máximo de concesión
- Modo autoritativo
- Creación de subredes
- Reservas de IP fija

#### DNS

Opciones interactivas disponibles:

- Reenviadores
- Creación de zonas
- Registros NS
- Registros host (A)
- Registros alias (CNAME)
- Registros puntero (PTR)
- Validación de zona y configuración

#### FTP

Opciones interactivas disponibles:

- Modo listen
- Banner de bienvenida
- Acceso anónimo
- Acceso de usuarios locales
- Chroot para usuarios locales
- Chroot escribible
- Permiso de escritura
- Umask
- Número máximo de conexiones
- Timeout de inicio de sesión
- Timeout de inactividad
- Número máximo de intentos
- Límite de transferencia para usuarios locales y anónimos

#### Mail

Opciones interactivas disponibles:

- MyOrigin
- Banner SMTP
- MyNetworks
- MyHostname
- Tamaño máximo de mensajes
- Formato del buzón local
- Tamaño máximo del buzón
- Activación/desactivación de TLS
- Ruta del certificado TLS
- Ruta de la clave TLS

### Gestión de usuarios

TLSA permite:

- Crear usuarios con directorio home, shell y contraseña
- Actualizar directorio home, grupo primario, grupos secundarios, bloqueo de cuenta, contraseña o shell
- Eliminar usuarios junto con su directorio personal

### Estructura del proyecto

- [services/](services/): clases y utilidades específicas de servicios
- [users/](users/): clases y utilidades de gestión de usuarios
- [caller.py](caller.py): selector entre servicios y usuarios
- [tlsa](tlsa): punto de entrada de la CLI
- [install.sh](install.sh): ayuda de instalación

### Notas y advertencias

- TLSA modifica ficheros dentro de `/etc`, así que solo debe usarse en sistemas administrados por ti.
- El programa asume que el servicio ya está instalado antes de configurarlo.
- Algunos flujos son intencionadamente interactivos y pueden cambiar configuración real del sistema.
- En el repositorio no se aprecian pruebas automatizadas.