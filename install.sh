#!/bin/bash

echo "Se realizará la instalación de los módulos y herramientas"
echo "necesarias para el funcionamiento del programa. Si alguna"
echo "no se instala correctamente, el funcionamiento del programa"
echo "podría no ser el esperado, provocando excepciones."


## Instalar comandos utilizados para funcionalidades de usuarios ##
apt-get install accountsservice -y &> /dev/null
if [ $? -ne 0 ]; then
	echo "ERROR: No se ha podido instalar el paquete accountsservice."
else echo "OK: userdel instalado."
fi


## Instalar paquetes y módulos necesarios para la ejecución del programa ##
apt-get install python3 -y &> /dev/null
if [ $? -ne 0 ]; then
	echo "ERROR: No se ha podido instalar Python."
else echo "OK: Python instalado."
fi

apt-get install python3-pip -y &> /dev/null
if [ $? -ne 0 ]; then
	echo "ERROR: No se ha podido instalar pip."
else echo "OK: Pip instalado."
fi

python3 -m pip install validators &> /dev/null
if [ $? -ne 0 ]; then
	echo "ERROR: No se ha podido instalar el módulo validators."
else echo "OK: Módulo validators instalado."
fi