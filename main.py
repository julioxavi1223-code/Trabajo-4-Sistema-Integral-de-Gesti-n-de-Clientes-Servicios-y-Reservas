from abc import ABC, abstractmethod
from datetime import datetime

# ─── Excepción personalizada ───────────────────────────────────────────────────
class ReservaError(Exception):
    pass

# ─── Log ───────────────────────────────────────────────────────────────────────
def guardar_log(mensaje):
    with open("log.txt", "a", encoding="utf-8") as f:
        f.write(f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] {mensaje}\n")

# ─── Cliente ───────────────────────────────────────────────────────────────────
class Cliente:
    def __init__(self, nombre, cedula, correo=""):
        if not nombre:
            raise ValueError("El nombre no puede estar vacío.")
        if not cedula:
            raise ValueError("La cédula no puede estar vacía.")
        self.__nombre = nombre
        self.__cedula = cedula
        self.__correo = correo

    def get_nombre(self):
        return self.__nombre

    def get_cedula(self):
        return self.__cedula

    def get_correo(self):
        return self.__correo

    def __str__(self):
        return f"{self.__nombre} (CC: {self.__cedula})"

# ─── Servicio (abstracto) ──────────────────────────────────────────────────────
class Servicio(ABC):
    def __init__(self, nombre, precio):
        self.nombre = nombre
        self.precio = precio

    @abstractmethod
    def calcular_costo(self, duracion=1, descuento=0, impuesto=0):
        pass

    @abstractmethod
    def describir(self):
        pass

    def validar_parametros(self, duracion, descuento):
        if duracion <= 0:
            raise ReservaError("La duración debe ser mayor a 0.")
        if descuento < 0 or descuento > 100:
            raise ReservaError("El descuento debe estar entre 0 y 100.")

    def __str__(self):
        return f"{self.nombre} - Base: ${self.precio:,.0f}"

# ─── Servicios concretos ───────────────────────────────────────────────────────
class Sala(Servicio):
    def calcular_costo(self, duracion=1, descuento=0, impuesto=0):
        self.validar_parametros(duracion, descuento)
        base = self.precio * 2 * duracion
        base -= base * (descuento / 100)
        base += base * (impuesto / 100)
        return round(base, 2)

    def describir(self):
        return f"Sala de reuniones. Precio base: ${self.precio}"

class Equipo(Servicio):
    def calcular_costo(self, duracion=1, descuento=0, impuesto=0):
        self.validar_parametros(duracion, descuento)
        base = (self.precio + 50) * duracion
        base -= base * (descuento / 100)
        base += base * (impuesto / 100)
        return round(base, 2)

    def describir(self):
        return f"Alquiler de equipo tecnológico. Precio base: ${self.precio}"

class Asesoria(Servicio):
    def calcular_costo(self, duracion=1, descuento=0, impuesto=0):
        self.validar_parametros(duracion, descuento)
        base = self.precio * 3 * duracion
        base -= base * (descuento / 100)
        base += base * (impuesto / 100)
        return round(base, 2)

    def describir(self):
        return f"Asesoría especializada. Precio base: ${self.precio}"

# ─── Reserva ───────────────────────────────────────────────────────────────────
class Reserva:
    def __init__(self, cliente, servicio, duracion=1, descuento=0, impuesto=0):
        if not isinstance(cliente, Cliente):
            raise ReservaError("El cliente no es válido.")
        if not isinstance(servicio, Servicio):
            raise ReservaError("El servicio no es válido.")
        self.cliente = cliente
        self.servicio = servicio
        self.duracion = duracion
        self.descuento = descuento
        self.impuesto = impuesto
        self.estado = "Pendiente"
        self.fecha = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    def confirmar(self):
        self.estado = "Confirmada"

    def cancelar(self):
        self.estado = "Cancelada"

    def costo_total(self):
        return self.servicio.calcular_costo(self.duracion, self.descuento, self.impuesto)

    def mostrar(self):
        print(f"  Cliente  : {self.cliente.get_nombre()} | CC: {self.cliente.get_cedula()}")
        print(f"  Servicio : {self.servicio.nombre}")
        print(f"  Duración : {self.duracion} hora(s)")
        print(f"  Descuento: {self.descuento}%")
        print(f"  Impuesto : {self.impuesto}%")
        print(f"  Costo    : ${self.costo_total():,.2f}")
        print(f"  Estado   : {self.estado}")
        print(f"  Fecha    : {self.fecha}")

# ─── Datos ─────────────────────────────────────────────────────────────────────
clientes = []
reservas = []

SERVICIOS_DISPONIBLES = [
    Sala("Sala de Reuniones VIP", 100),
    Sala("Sala de Conferencias", 80),
    Equipo("Alquiler de Proyector", 60),
    Equipo("Alquiler de Computador", 90),
    Asesoria("Asesoria Tecnica", 50),
    Asesoria("Asesoria Juridica", 70),
]

# ─── Funciones de menú ─────────────────────────────────────────────────────────
def registrar_cliente():
    print("\n--- Registrar Cliente ---")
    try:
        nombre = input("Nombre: ").strip()
        cedula = input("Cedula: ").strip()
        correo = input("Correo (opcional): ").strip()
        cliente = Cliente(nombre, cedula, correo)
        clientes.append(cliente)
        guardar_log(f"Cliente registrado: {nombre} CC {cedula}")
        print(f"Cliente '{nombre}' registrado exitosamente.")
    except ValueError as e:
        print(f"Error: {e}")
        guardar_log(f"Error al registrar cliente: {e}")

def crear_reserva():
    print("\n--- Crear Reserva ---")
    if not clientes:
        print("No hay clientes registrados.")
        return
    print("Clientes disponibles:")
    for i, c in enumerate(clientes):
        print(f"  {i+1}. {c}")
    try:
        idx_c = int(input("Seleccione cliente (numero): ")) - 1
        if idx_c < 0 or idx_c >= len(clientes):
            raise ReservaError("Cliente no valido.")

        print("\nServicios disponibles:")
        for i, s in enumerate(SERVICIOS_DISPONIBLES):
            print(f"  {i+1}. {s}")
            print(f"      {s.describir()}")

        idx_s = int(input("Seleccione servicio (numero): ")) - 1
        if idx_s < 0 or idx_s >= len(SERVICIOS_DISPONIBLES):
            raise ReservaError("Servicio no valido.")

        duracion = int(input("Duracion en horas (ej: 1, 2, 3): "))
        descuento = float(input("Descuento % (0 si no hay): "))
        impuesto = float(input("Impuesto % (0 si no hay): "))

        reserva = Reserva(clientes[idx_c], SERVICIOS_DISPONIBLES[idx_s], duracion, descuento, impuesto)
        reserva.confirmar()
        reservas.append(reserva)
        guardar_log(f"Reserva creada: {clientes[idx_c].get_nombre()} -> {SERVICIOS_DISPONIBLES[idx_s].nombre} | {duracion}h | Costo: ${reserva.costo_total()}")
        print(f"Reserva creada. Costo total: ${reserva.costo_total():,.2f}")

    except (ValueError, IndexError):
        print("Opcion invalida.")
        guardar_log("Error: opcion invalida al crear reserva.")
    except ReservaError as e:
        print(f"Error: {e}")
        guardar_log(f"Error de reserva: {e}")

def ver_reservas():
    print("\n--- Listado de Reservas ---")
    if not reservas:
        print("  No hay reservas registradas.")
        return
    for i, r in enumerate(reservas, 1):
        print(f"\n  Reserva #{i}")
        r.mostrar()

def cancelar_reserva():
    print("\n--- Cancelar Reserva ---")
    if not reservas:
        print("No hay reservas para cancelar.")
        return
    ver_reservas()
    try:
        idx = int(input("\nNumero de reserva a cancelar: ")) - 1
        if idx < 0 or idx >= len(reservas):
            raise ReservaError("Numero invalido.")
        reservas[idx].cancelar()
        guardar_log(f"Reserva cancelada: {reservas[idx].cliente.get_nombre()}")
        print("Reserva cancelada.")
    except (ValueError, IndexError):
        print("Opcion invalida.")
    except ReservaError as e:
        print(f"Error: {e}")

def menu():
    while True:
        print("\n" + "="*40)
        print("   SISTEMA DE RESERVAS - Software FJ")
        print("="*40)
        print("  1. Registrar cliente")
        print("  2. Crear reserva")
        print("  3. Ver todas las reservas")
        print("  4. Cancelar reserva")
        print("  5. Salir")
        print("="*40)
        opcion = input("  Seleccione una opcion: ").strip()

        if opcion == "1":
            registrar_cliente()
        elif opcion == "2":
            crear_reserva()
        elif opcion == "3":
            ver_reservas()
        elif opcion == "4":
            cancelar_reserva()
        elif opcion == "5":
            guardar_log("Sistema cerrado.")
            print("\nSistema cerrado. Hasta luego!\n")
            break
        else:
            print("Opcion no valida.")

# ─── Inicio ────────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    guardar_log("Sistema iniciado.")
    menu()