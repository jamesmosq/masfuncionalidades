import flet as ft
import mysql.connector
from mysql.connector import Error


class ProductoApp:
    def __init__(self, page: ft.Page):
        # Configurar la página con dimensiones fijas
        page.title = "Registro de Productos"
        page.window.width = 500  # Ancho fijo
        page.window.height = 700  # Alto fijo
        page.window.resizable = False  # Deshabilitar cambio de tamaño
        page.window.minimizable = True
        page.window.maximizable = False

        page.vertical_alignment = ft.MainAxisAlignment.CENTER
        page.horizontal_alignment = ft.MainAxisAlignment.CENTER

        # Configuración de conexión a MySQL
        self.host = "localhost"
        self.usuario = "root"
        self.contrasena = "base1234"
        self.base_de_datos = "productos_db"

        # Establecer conexión y crear base de datos
        self.crear_base_de_datos()
        self.crear_tabla()

        # Campos de entrada
        self.nombre = ft.TextField(
            label="Nombre del Producto",
            width=400,
            height=50,
            text_size=14
        )
        self.codigo = ft.TextField(
            label="Código de Producto",
            width=400,
            height=50,
            text_size=14
        )
        self.precio = ft.TextField(
            label="Precio",
            width=400,
            height=50,
            keyboard_type=ft.KeyboardType.NUMBER,
            text_size=14
        )
        self.categoria = ft.TextField(
            label="Categoría",
            width=400,
            height=50,
            text_size=14
        )
        self.descripcion = ft.TextField(
            label="Descripción",
            width=400,
            height=100,
            multiline=True,
            min_lines=3,
            max_lines=3,
            text_size=14
        )

        # Botón de guardar
        self.btn_guardar = ft.ElevatedButton(
            "Guardar Producto",
            width=400,
            height=50,
            on_click=self.guardar_producto
        )

        # Mensaje de estado
        self.mensaje = ft.Text("", color=ft.Colors.GREEN, size=12)

        # Contenido principal
        main_column = ft.Column(
            [
                ft.Text(
                    "Registro de Producto",
                    size=24,
                    weight=ft.FontWeight.BOLD
                ),
                self.nombre,
                self.codigo,
                self.precio,
                self.categoria,
                self.descripcion,
                self.btn_guardar,
                self.mensaje
            ],
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
            spacing=10,
            width=500,
            height=700,
            scroll=ft.ScrollMode.AUTO
        )

        # Agregar contenido a la página
        page.add(main_column)

    def conectar(self):
        """Establecer conexión a MySQL"""
        try:
            conexion = mysql.connector.connect(
                host=self.host,
                user=self.usuario,
                password=self.contrasena,
                database=self.base_de_datos
            )
            return conexion
        except Error as e:
            print(f"Error al conectar a MySQL: {e}")
            return None

    def crear_base_de_datos(self):
        """Crear base de datos si no existe"""
        try:
            # Conexión sin especificar base de datos
            conexion = mysql.connector.connect(
                host=self.host,
                user=self.usuario,
                password=self.contrasena
            )
            cursor = conexion.cursor()

            # Crear base de datos si no existe
            cursor.execute(f"CREATE DATABASE IF NOT EXISTS {self.base_de_datos}")

            cursor.close()
            conexion.close()
        except Error as e:
            print(f"Error al crear base de datos: {e}")

    def crear_tabla(self):
        """Crear tabla de productos si no existe"""
        try:
            conexion = self.conectar()
            if conexion:
                cursor = conexion.cursor()
                cursor.execute('''
                    CREATE TABLE IF NOT EXISTS productos (
                        id INT AUTO_INCREMENT PRIMARY KEY,
                        nombre VARCHAR(255) NOT NULL,
                        codigo VARCHAR(100) NOT NULL,
                        precio DECIMAL(10, 2) NOT NULL,
                        categoria VARCHAR(100) NOT NULL,
                        descripcion TEXT
                    )
                ''')
                conexion.commit()
                cursor.close()
                conexion.close()
        except Error as e:
            print(f"Error al crear tabla: {e}")

    def guardar_producto(self, e):
        """Guardar producto en la base de datos"""
        # Validar campos
        if not all([
            self.nombre.value,
            self.codigo.value,
            self.precio.value,
            self.categoria.value
        ]):
            self.mensaje.value = "Por favor, complete todos los campos obligatorios"
            self.mensaje.color = ft.Colors.RED
            self.nombre.page.update()
            return

        try:
            # Convertir precio a float
            precio = float(self.precio.value)

            # Conectar a la base de datos
            conexion = self.conectar()
            if not conexion:
                raise Exception("No se pudo establecer conexión a la base de datos")

            # Insertar producto
            cursor = conexion.cursor()
            cursor.execute('''
                INSERT INTO productos 
                (nombre, codigo, precio, categoria, descripcion) 
                VALUES (%s, %s, %s, %s, %s)
            ''', (
                self.nombre.value,
                self.codigo.value,
                precio,
                self.categoria.value,
                self.descripcion.value
            ))
            conexion.commit()

            # Limpiar campos después de guardar
            self.mensaje.value = "Producto guardado exitosamente"
            self.mensaje.color = ft.Colors.GREEN

            # Limpiar campos
            self.nombre.value = ""
            self.codigo.value = ""
            self.precio.value = ""
            self.categoria.value = ""
            self.descripcion.value = ""

            # Cerrar cursor y conexión
            cursor.close()
            conexion.close()

        except ValueError:
            self.mensaje.value = "El precio debe ser un número válido"
            self.mensaje.color = ft.Colors.RED
        except mysql.connector.Error as e:
            self.mensaje.value = f"Error al guardar: {str(e)}"
            self.mensaje.color = ft.Colors.RED
        except Exception as e:
            self.mensaje.value = f"Error: {str(e)}"
            self.mensaje.color = ft.Colors.RED

        # Actualizar la página para mostrar cambios
        self.nombre.page.update()


def main(page: ft.Page):
    app = ProductoApp(page)


# Ejecutar la aplicación
ft.app(target=main)