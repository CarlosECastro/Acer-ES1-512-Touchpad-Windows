# Diagnóstico de solo lectura (no modifica nada). Ejecutar en PowerShell como administrador.
# 1) Dispositivos ACPI presentes (aquí debería verse ACPI\ELAN0501 si el bus I2C funciona)
Get-PnpDevice -PresentOnly |
  Where-Object InstanceId -like 'ACPI\*' |
  Format-Table FriendlyName, InstanceId, Status -AutoSize

# 2) Estado del controlador I2C de Intel Bay Trail (ID 80860F41):
#    'Service' vacío = ningún driver de función enlazado.
Get-PnpDevice -PresentOnly |
  Where-Object InstanceId -like 'ACPI\80860F*' |
  Format-List FriendlyName, InstanceId, Status, Problem, Service

# 3) Controladores GPIO (INT33FC) usados para la interrupción del touchpad
Get-PnpDevice -PresentOnly |
  Where-Object InstanceId -like 'ACPI\INT33FC*' |
  Format-Table FriendlyName, InstanceId, Status -AutoSize
