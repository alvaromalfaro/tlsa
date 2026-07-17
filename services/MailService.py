#!/usr/bin/env python3
import subprocess
import sys
import time
import os
from .Service import Service

class MailService(Service):
    def configure(self):
        self.search_service(service="postfix.service")

        while True:
            subprocess.run("clear", shell=True)
            self.display_menu()
            option = self.get_option(start=1, end=12)

            if option == 11:
                sys.exit(0)

            if option == 1:
                self.set_myorigin()
            elif option == 2:
                self.set_banner()
            elif option == 3:
                self.set_mynetworks()
            elif option == 4:
                self.set_myhostname()
            elif option == 5:
                self.set_msgsize()
            elif option == 6:
                self.set_mailbox()
            elif option == 7:
                self.set_mailboxsize()
            elif option == 8:
                self.set_tls()
            elif option == 9:
                self.set_tlscert()
            elif option == 10:
                self.set_tlskey()

    def display_menu(self):
        print("Configurando servicio de correo. Opciones Postfix:")
        print("    1.- MyOrigin: configurar nombre de dominio que añadir a correos enviados desde el servidor.")
        print("    2.- SMTP Banner: configurar un mensaje de bienvenida.")
        print("    3.- MyNetworks: configurar redes en las que permitir el envío y recepción de correo.")
        print("    4.- MyHostname: configurar el FQDN del equipo servidor de correo.")
        print("    5.- Message size: configurar tamaño máximo permitido para los mensajes.")
        print("    6.- Home Mailbox: configurar formato del buzón (Maildir o Mailbox).")
        print("    7.- Mailbox size: configurar tamaño máximo permitido para los buzones.")
        print("    8.- Use TLS: habilitar el cifrado TLS.")
        print("    9.- TLS Cert file: configurar un fichero de certificado para el cifrado TLS.")
        print("   10.- TLS Key file: configurar un fichero de clave para el cifrado TLS.")
        print("   11.- Salir.")

    def set_myorigin(self):
        subprocess.run("clear", shell=True)
        print("# Configurando nombre de dominio que aparecerá en los correos enviados desde el servidor.")

        while True:
            domain = input("Indica el dominio (vacío para asignar /etc/mailname) -> ")

            if domain == "":
                domain = "/etc/mailname"
                break

            if not self.check_domain(domain):
                print("ERROR: Debes especificar un dominio válido.")
                continue

            break

        self.change_config_file(file="/etc/postfix/main.cf", pattern=r".*myorigin = .*", repl=f"myorigin = {domain}")
        print("OK: Origen de correo configurado correctamente.")
        time.sleep(2)

    def set_banner(self):
        subprocess.run("clear", shell=True)
        print("# Configurando mensaje de bienvenida SMTP.")

        while True:
            banner = input("Indica el mensaje de bienvenida -> ")

            if banner == "":
                print("ERROR: El mensaje de bienvenida no puede estar vacío.")
                continue

            break

        self.change_config_file(file="/etc/postfix/main.cf", pattern=r".*smtpd_banner = .*", repl=f"smtpd_banner = {banner}")
        print("OK: Mensaje de bienvenida configurado correctamente.")
        time.sleep(2)

    def set_mynetworks(self):
        subprocess.run("clear", shell=True)
        print("# Configurando redes en las que permitir envío de correo.")

        networks_list = []
        while True:
            network = input("Indica una red en formato CIDR (o vacío para salir) -> ")

            if network == "":
                break

            if not self.check_cidr(network):
                print("ERROR: Debes especificar una red con formato válido.")
                continue

            networks_list.append(network)

        networks = " ".join(networks_list)
        self.change_config_file(file="/etc/postfix/main.cf", pattern=r"mynetworks = .*", repl=f"mynetworks = {networks}")
        print("OK: Redes en las que permitir envío de correo configuradas.")
        time.sleep(2)

    def set_myhostname(self):
        subprocess.run("clear", shell=True)
        print("# Configurando el FQDN del equipo servidor.")

        while True:
            fqdn = input("Indica el FQDN del equipo servidor de correo -> ")

            if fqdn[-1] == ".":
                fqdn = fqdn[:-1]

            if fqdn == "" or not self.check_domain(fqdn):
                print("ERROR: Debes indicar un FQDN válido.")
                continue

            break

        self.change_config_file(file="/etc/postfix/main.cf", pattern=r"myhostname = .*", repl=f"myhostname = {fqdn}")
        print("OK: FQDN configurado correctamente.")
        time.sleep(2)

    def set_msgsize(self):
        subprocess.run("clear", shell=True)
        print("# Configurando el tamaño máximo permitido de los mensajes.")

        search = subprocess.run("grep message_size_limit /etc/postfix/main.cf", shell=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        while True:
            try:
                size = int(input("Indica el tamaño máximo de los mensajes (bytes) -> "))

                if size < 1:
                    raise ValueError
            except ValueError:
                print("ERROR: El tamaño máximo de mensaje debe ser un número entero positivo.")
                continue
            else:
                break

        if search.returncode != 0:
            self.append_config_file(file="/etc/postfix/main.cf", text=f"message_size_limit = {size}\n")
        else:
            self.change_config_file(file="/etc/postfix/main.cf", pattern=r"message_size_limit = .*", repl=f"message_size_limit = {size}")

        print("OK: Tamaño máximo de mensajes configurado.")
        time.sleep(2)

    def set_mailbox(self):
        subprocess.run("clear", shell=True)
        print("# Configurando el tipo de buzón de correo.")

        search = subprocess.run("grep 'home_mailbox =' /etc/postfix/main.cf", shell=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        print("Formatos de buzón aceptados:\n\t1.- Mailbox\n\t2.- Maildir")
        while True:
            try:
                type = int(input("Indica '1' o '2' para seleccionar el tipo de buzón -> "))

                if type not in (1, 2):
                    raise ValueError
            except ValueError:
                print("ERROR: Debes especifica una opción válida.")
                continue
            else:
                break

        if type == 1:
            mailbox = "Mailbox"
        else:
            mailbox = "Maildir/"

        if search.returncode != 0:
            self.append_config_file(file="/etc/postfix/main.cf", text=f"home_mailbox = {mailbox}\n")
        else:
            self.change_config_file(file="/etc/postfix/main.cf", pattern=r"home_mailbox = .*", repl=f"home_mailbox = {mailbox}")

        print("OK: Formato de buzón configurado.")
        time.sleep(2)

    def set_mailboxsize(self):
        subprocess.run("clear", shell=True)
        print("# Configurando el tamaño máximo de los buzones.")

        while True:
            try:
                size = int(input("Indica el tamaño máximo de los buzones (bytes) -> "))

                if size < 1:
                    raise ValueError
            except ValueError:
                print("ERROR: El tamaño máximo de buzón debe ser un número entero positivo.")
                continue
            else:
                break

        self.change_config_file(file="/etc/postfix/main.cf", pattern=r"mailbox_size_limit = .*", repl=f"mailbox_size_limit = {size}")
        print("OK: Tamaño máximo de buzón configurado.")
        time.sleep(2)

    def set_tls(self):
        subprocess.run("clear", shell=True)
        print("# Habilitar el cifrado TLS.")

        tls = subprocess.getoutput("grep 'smtpd_use_tls' /etc/postfix/main.cf")
        if tls == "smtpd_use_tls=yes":
            confirm = input("Cifrado TLS habilitado. ¿Deshabilitar (y/N)? ")
            if confirm.upper() == "Y":
                self.change_config_file(file="/etc/postfix/main.cf", pattern=r"smtpd_use_tls=yes", repl=f"smtpd_use_tls=no")
                print("OK: Cifrado TLS deshabilitado.")
        elif tls == "smtpd_use_tls=no":
            confirm = input("Cifrado TLS deshabilitado. ¿Habilitar (y/N)? ")
            if confirm.upper() == "Y":
                self.change_config_file(file="/etc/postfix/main.cf", pattern=r"smtpd_use_tls=no", repl=f"smtpd_use_tls=yes")
                print("OK: Cifrado TLS habilitado.")
            pass
        time.sleep(2)

    def set_tlscert(self):
        subprocess.run("clear", shell=True)
        print("# Configurando archivo de certificado para cifrado TLS.")

        search = subprocess.getoutput("grep 'smtpd_tls_cert_file' /etc/postfix/main.cf")
        print(f"{search.split('=')[1]} configurado como archivo de certificado.")
        confirm = input("¿Cambiar (y/N)? ")
        if confirm.upper() == "Y":
            while True:
                crt = input("Indica la ruta absoluta al fichero de certificado -> ")
                if not os.path.isabs(crt):
                    print("ERROR: Debes indicar una ruta absoluta.")
                    continue
                if not os.path.isfile(crt):
                    print("ERROR: Debes indicar un fichero existente.")
                    continue

                self.change_config_file(file="/etc/postfix/main.cf", pattern=r"smtpd_tls_cert_file=.*", repl=f"smtpd_tls_cert_file={crt}")
                print("OK: Fichero de certificado configurado")
                break
        time.sleep(2)

    def set_tlskey(self):
        subprocess.run("clear", shell=True)
        print("# Configurando archivo de clave para cifrado TLS.")

        search = subprocess.getoutput("grep 'smtpd_tls_key_file' /etc/postfix/main.cf")
        print(f"{search.split('=')[1]} configurado como archivo de clave.")
        confirm = input("¿Cambiar (y/N)? ")
        if confirm.upper() == "Y":
            while True:
                key = input("Indica la ruta absoluta al fichero de clave -> ")
                if not os.path.isabs(key):
                    print("ERROR: Debes indicar una ruta absoluta.")
                    continue
                if not os.path.isfile(key):
                    print("ERROR: Debes indicar un fichero existente.")
                    continue

                self.change_config_file(file="/etc/postfix/main.cf", pattern=r"smtpd_tls_key_file=.*", repl=f"smtpd_tls_key_file={key}")
                print("OK: Fichero de clave configurado.")
                break
        time.sleep(2)
