#!/usr/bin/env python3
import subprocess
import time
import re
import sys
from .Service import Service

class FtpService(Service):
    def configure(self):
        self.search_service(service="vsftpd.service")

        while True:
            subprocess.run("clear", shell=True)
            self.display_menu()
            option = self.get_option(start=1, end=16)

            if option == 15:
                sys.exit(0)

            if option == 1:
                self.set_listen()
            elif option == 2:
                self.set_banner()
            elif option == 3:
                self.set_anon()
            elif option == 4:
                self.set_local()
            elif option == 5:
                self.set_chroot()
            elif option == 6:
                self.set_chroot_write()
            elif option == 7:
                self.set_write()
            elif option == 8:
                self.set_umask()
            elif option == 9:
                self.set_max_clients()
            elif option == 10:
                self.set_accept_timeout()
            elif option == 11:
                self.set_idle_timeout()
            elif option == 12:
                self.set_max_fails()
            elif option == 13:
                self.set_local_rate()
            elif option == 14:
                self.set_anon_rate()

    def display_menu(self):
        print("# Configurando FTP. Opciones:")
        print("    1.- Listen: iniciar FTP automáticamente cuando se inicie el equipo.")
        print("    2.- Mensaje de bienvenida: configurar un mensaje que mostrar a los usuarios al iniciar sesión.")
        print("    3.- Usuarios anónimos: permitir o denegar el acceso a usuarios anónimos.")
        print("    4.- Usuarios locales: permitir o denegar el acceso a usuarios locales.")
        print("    5.- Chroot: enjaular a usuarios locales en su directorio home.")
        print("    6.- Escritura chroot: permitir a usuarios enjaulados subir archivos en su directorio home.")
        print("    7.- Escritura: permitir subir archivos a usuarios locales.")
        print("    8.- Umask: configurar valor de umask para nuevos archivos y directorios.")
        print("    9.- Conexiones: configurar número máximo de conexiones simultáneas.")
        print("   10.- Tiempo para acceder: número máximo de segundos que tendrá el usuario para iniciar sesión.")
        print("   11.- Tiempo de ausencia: número máximo de segundos que podrá estar el usuario sin realizar ninguna acción.")
        print("   12.- Intentos de inicio de sesión: número máximo de intentos de inicio de sesión que podrá realizar el usuario antes de que el servidor cierre la conexión.")
        print("   13.- Ratio para usuarios locales: ratio de transferencia máximo que tendrán los usuarios locales.")
        print("   14.- Ratio para usuarios anónimos: ratio de transferencia máximo que tendrán los usuarios anónimos.")
        print("   15.- Salir.")

    def set_listen(self):
        subprocess.run("clear", shell=True)
        print("# Configurando FTP para iniciar automáticamente.")

        confirm = input("¿Configurar FTP como un demonio (servicio) para que inicie automáticamente (y/N)? ")
        if confirm.upper() == "Y":
            self.change_config_file(file="/etc/vsftpd.conf", pattern=r"[^ ]listen=.*", repl=f"\nlisten=YES")
            self.change_config_file(file="/etc/vsftpd.conf", pattern=r"[^ ]listen_ipv6=YES", repl=f"\n#listen_ipv6=YES")
            print("OK: FTP configurado como servicio.")
            time.sleep(2)

    def set_banner(self):
        subprocess.run("clear", shell=True)
        print("# Configurando mensaje de bienvenida.")

        banner = input("Introduce el mensaje -> ")
        confirm = input(f"Mensaje de bienvenida:\n{banner}\n¿Asignar (y/N)? ")
        if confirm.upper() == "Y":
            self.change_config_file(file="/etc/vsftpd.conf", pattern=r".*ftpd_banner=.*", repl=f"\nftpd_banner={banner}")
            print("OK: Mensaje de bienvenida configurado.")
            time.sleep(2)

    def set_anon(self):
        subprocess.run("clear", shell=True)
        print("# Configurando acceso para usuarios anónimos.")

        anon = subprocess.getoutput("grep 'anonymous_enable=' /etc/vsftpd.conf")
        if anon == "anonymous_enable=YES":
            confirm = input("Acceso anónimo habilitado. ¿Deshabilitar (y/N)? ")
            if confirm.upper() == "Y":
                self.change_config_file(file="/etc/vsftpd.conf", pattern=r"anonymous_enable=YES", repl=f"\nanonymous_enable=NO")
                print("OK: Acceso anónimo deshabilitado.")
                time.sleep(2)
        elif anon == "anonymous_enable=NO":
            confirm = input("Acceso anónimo deshabilitado. ¿Habilitar (y/N)? ")
            if confirm.upper() == "Y":
                self.change_config_file(file="/etc/vsftpd.conf", pattern=r"anonymous_enable=NO", repl=f"\nanonymous_enable=YES")
                print("OK: Acceso anónimo habilitado.")
                time.sleep(2)

    def set_local(self):
        subprocess.run("clear", shell=True)
        print("# Configurando acceso para usuarios locales.")

        local = subprocess.getoutput("grep 'local_enable=' /etc/vsftpd.conf")
        if local == "local_enable=YES":
            confirm = input("Acceso para usuarios locales habilitado. ¿Deshabilitar (y/N)? ")
            if confirm.upper() == "Y":
                self.change_config_file(file="/etc/vsftpd.conf", pattern=r"local_enable=YES", repl=f"\nlocal_enable=NO")
                print("OK: Acceso para usuarios locales deshabilitado.")
                time.sleep(2)
        elif local == "local_enable=NO":
            confirm = input("Acceso para usuarios locales deshabilitado. ¿Habilitar (y/N)? ")
            if confirm.upper() == "Y":
                self.change_config_file(file="/etc/vsftpd.conf", pattern=r"local_enable=NO", repl=f"\nlocal_enable=YES")
                print("OK: Acceso para usuarios locales habilitado.")
                time.sleep(2)

    def set_chroot(self):
        subprocess.run("clear", shell=True)
        print("# Configurando la enjaulación de usuarios locales en su directorio home.")

        chroot = subprocess.getoutput("grep 'chroot_local_user=' /etc/vsftpd.conf")
        if chroot[0] == "#" or chroot.split("\n")[0] == "chroot_local_user=NO":
            confirm = input("Los usuarios locales no están enjaulados. ¿Enjaularlos en su directorio home (y/N)? ")
            if confirm.upper() == "Y":
                self.change_config_file(file="/etc/vsftpd.conf", pattern=r".*chroot_local_user=.*", repl=f"\nchroot_local_user=YES")
                print("OK: Usuarios locales enjaulados en su directorio home.")
                time.sleep(2)
        elif chroot.split("\n")[0] == "chroot_local_user=YES":
            confirm = input("Usuarios locales enjaulados en su directorio home. ¿Desenjaular (y/N)? ")
            if confirm.upper() == "Y":
                self.change_config_file(file="/etc/vsftpd.conf", pattern=r"chroot_local_user=YES", repl=f"\nchroot_local_user=NO")
                print("OK: Usuarios locales desenjaulados.")
                time.sleep(2)

    def set_chroot_write(self):
        subprocess.run("clear", shell=True)
        print("# Configurando permiso de subida a directorio home para usuarios enjaulados.")

        write = subprocess.getoutput("grep 'allow_writeable_chroot=' /etc/vsftpd.conf")
        if write == "" or write[0] == "#" or write == "allow_writeable_chroot=NO":
            confirm = input("Los usuarios enjaulados no tienen permiso de subida de archivos. ¿Habilitar (y/N)? ")
            if confirm.upper() == "Y":
                self.append_config_file(file="/etc/vsftpd.conf", text=f"\nallow_writeable_chroot=YES")
                print("OK: Permiso de subida de archivos habilitado para usuarios enjaulados.")
                time.sleep(2)
        elif write == "allow_writeable_chroot=YES":
            confirm = input("Los usuarios enjaulados tienen permiso de subida de archivos. ¿Deshabilitar (y/N)? ")
            if confirm.upper() == "Y":
                self.change_config_file(file="/etc/vsftpd.conf", pattern=r".*allow_writeable_chroot=YES", repl=f"\nallow_writeable_chroot=NO")
                print("OK: Subida de archivos deshabilitada para usuarios enjaulados.")
                time.sleep(2)

    def set_write(self):
        subprocess.run("clear", shell=True)
        print("# Configurando permiso de subida de archivos para usuarios locales.")

        write = subprocess.getoutput("grep 'write_enable=' /etc/vsftpd.conf")
        if write[0] == "#" or write == "write_enable=NO":
            confirm = input("Los usuarios locales no tiene permiso de subida de archivos. ¿Habilitar (y/N)? ")
            if confirm.upper() == "Y":
                self.change_config_file(file="/etc/vsftpd.conf", pattern=r".*write_enable=.*", repl=f"\nwrite_enable=YES")
                print("OK: Permiso de subida de archivos habilitado.")
                time.sleep(2)
        else:
            confirm = input("Los usuarios locales tienen permiso de subida de archivos. ¿Deshabilitar (y/N)? ")
            if confirm.upper() == "Y":
                self.change_config_file(file="/etc/vsftpd.conf", pattern=r"write_enable=YES", repl=f"\nwrite_enable=NO")
                print("OK: Permiso de subida de archivos deshabilitado.")
                time.sleep(2)

    def set_umask(self):
        subprocess.run("clear", shell=True)
        print("# Configurando valor de umask para usuarios locales.")

        while True:
            umask = input("Introduce el valor de umask -> ")
            if not re.match(pattern=r"[0-7]{3}", string=umask):
                print("ERROR: El valor de umask debe ser un número entre 000 y 777.")
                continue

            break

        self.change_config_file(file="/etc/vsftpd.conf", pattern=r".*local_umask=.*", repl=f"\nlocal_umask={umask}")
        print(f"OK: Valor de umask {umask} configurado para usuarios locales.")
        time.sleep(2)

    def set_max_clients(self):
        subprocess.run("clear", shell=True)
        print("# Configurando el número máximo de conexiones simultáneas.")

        while True:
            try:
                connections = int(input("Introduce el número máximo de conexiones simultáneas -> "))
                if connections < 1:
                    raise ValueError
                break
            except ValueError:
                print("ERROR: Debes especificar un número de conexiones válido.")
                time.sleep(2)

        self.change_config_file(file="/etc/vsftpd.conf", pattern=r".*max_clients=.*", repl=f"\nmax_clients={connections}")
        print(f"OK: Número máximo de conexiones simultáneas configurado a {connections}.")
        time.sleep(2)

    def set_accept_timeout(self):
        subprocess.run("clear", shell=True)
        print("# Configurando tiempo máximo para iniciar sesión.")

        while True:
            try:
                seconds = int(input("Introduce el tiempo máximo (segundos) -> "))
                if seconds < 10:
                    raise ValueError
                break
            except  ValueError:
                print("ERROR: Debes especificar un número máximo de segundos superior a 10.")
                time.sleep(2)

        self.change_config_file(file="/etc/vsftpd.conf", pattern=r".*accept_timeout=.*", repl=f"\naccept_timeout={seconds}")
        print(f"OK: Tiempo máximo para iniciar sesión configurado a {seconds} segundos.")
        time.sleep(2)

    def set_idle_timeout(self):
        subprocess.run("clear", shell=True)
        print("# Configurando tiempo máximo que el usuario podrá estar ausente.")

        while True:
            try:
                seconds = int(input("Introduce el tiempo máximo (segundos) -> "))
                if seconds < 1:
                    raise ValueError
                break
            except ValueError:
                print("ERROR: Debes especificar un número máximo de segundos válido.")
                time.sleep(2)

        self.change_config_file(file="/etc/vsftpd.conf", pattern=r".*idle_session_timeout=.*", repl=f"\nidle_session_timeout={seconds}")
        print(f"OK: Tiempo máximo que el usuario podrá estar ausente configurado a {seconds} segundos.")
        time.sleep(2)

    def set_max_fails(self):
        subprocess.run("clear", shell=True)
        print("# Configurando número máximo de intentos de inicio de sesión.")

        while True:
            try:
                attempts = int(input("Introduce el número máximo de intentos -> "))
                if attempts < 0:
                    raise ValueError
                break
            except ValueError:
                print("ERROR: Debes especificar un número de intentos válido.")
                time.sleep(2)

        self.change_config_file(file="/etc/vsftpd.conf", pattern=r".*max_login_fails=.*", repl=f"\nmax_login_fails={attempts}")
        print(f"OK: Número máximo de intentos de inicio de sesión configurado a {attempts}.")
        time.sleep(2)

    def set_local_rate(self):
        subprocess.run("clear", shell=True)
        print("# Configurando ratio de transferencia máximo para usuarios locales.")

        while True:
            try:
                rate = int(input("Introduce el ratio (KB/s) -> "))
                if rate < 0:
                    raise ValueError
                break
            except ValueError:
                print("ERROR: Debes especificar un ratio de transferencia válido.")
                time.sleep(2)

        self.change_config_file(file="/etc/vsftpd.conf", pattern=r".*local_max_rate=.*", repl=f"\nlocal_max_rate={rate}")
        print(f"OK: Ratio de transferencia máximo para usuario locales configurado a {rate} KB/s.")
        time.sleep(2)

    def set_anon_rate(self):
        subprocess.run("clear", shell=True)
        print("# Configurando ratio de transferencia máximo para usuarios anónimos.")

        while True:
            try:
                rate = int(input("Introduce el ratio (KB/s) -> "))
                if rate < 0:
                    raise ValueError
                break
            except ValueError:
                print("ERROR: Debes especificar un ratio de transferencia válido.")
                time.sleep(2)

        self.change_config_file(file="/etc/vsftpd.conf", pattern=r".*anon_max_rate=.*", repl=f"\nanon_max_rate={rate}")
        print("OK: Ratio de transferencia máximo para usuarios anónimos configurado.")
        time.sleep(2)
