import flet as ft
import mysql.connector
from mysql.connector import Error


class ProductoApp:
    def __init__(self, page: ft.Page):
        # Configurar la página con dimensiones fijas
        page.title = "Gestión de Productos"
        page.window.width = 600
        page.window.height = 800
        page.window.resizable = False
        page.window.minimizable = True
        page.window.maximizable = False

        # Configurar tema y colores para toda la aplicación
        page.theme = ft.Theme(
            color_scheme=ft.ColorScheme(
                primary=ft.colors.BLUE_500,
                on_primary=ft.colors.WHITE,
                surface=ft.colors.BLUE_GREY_50,
                background=ft.colors.WHITE,
            )
        )
        page.bgcolor = ft.colors.BLUE_GREY_50  # Fondo general más suave

        page.vertical_alignment = ft.MainAxisAlignment.CENTER
        page.horizontal_alignment = ft.MainAxisAlignment.CENTER

        # Configuración de conexión a MySQL
        self.host = "localhost"
        self.usuario = "root"
        self.contrasena = "base1234"
        self.base_de_datos = "productos_db"

        # Variable para seguimiento del producto seleccionado para editar
        self.producto_seleccionado_id = None

        # Establecer conexión y crear base de datos
        self.crear_base_de_datos()
        self.crear_tabla()

        # Campos de entrada
        self.nombre = ft.TextField(
            label="Nombre del Producto",
            width=400,
            height=50,
            text_size=14,
            border_color=ft.colors.BLUE_GREY_300,
            focused_border_color=ft.colors.BLUE_500,
            label_style=ft.TextStyle(color=ft.colors.BLUE_GREY_700)
        )
        self.codigo = ft.TextField(
            label="Código de Producto",
            width=400,
            height=50,
            text_size=14,
            border_color=ft.colors.BLUE_GREY_300,
            focused_border_color=ft.colors.BLUE_500,
            label_style=ft.TextStyle(color=ft.colors.BLUE_GREY_700)
        )
        self.precio = ft.TextField(
            label="Precio",
            width=400,
            height=50,
            keyboard_type=ft.KeyboardType.NUMBER,
            text_size=14,
            border_color=ft.colors.BLUE_GREY_300,
            focused_border_color=ft.colors.BLUE_500,
            label_style=ft.TextStyle(color=ft.colors.BLUE_GREY_700)
        )
        self.categoria = ft.TextField(
            label="Categoría",
            width=400,
            height=50,
            text_size=14,
            border_color=ft.colors.BLUE_GREY_300,
            focused_border_color=ft.colors.BLUE_500,
            label_style=ft.TextStyle(color=ft.colors.BLUE_GREY_700)
        )
        self.descripcion = ft.TextField(
            label="Descripción",
            width=400,
            height=100,
            multiline=True,
            min_lines=3,
            max_lines=3,
            text_size=14,
            border_color=ft.colors.BLUE_GREY_300,
            focused_border_color=ft.colors.BLUE_500,
            label_style=ft.TextStyle(color=ft.colors.BLUE_GREY_700)
        )

        # Botones del formulario
        self.btn_guardar = ft.ElevatedButton(
            "Guardar Producto",
            width=130,
            height=50,
            style=ft.ButtonStyle(
                color=ft.colors.WHITE,
                bgcolor=ft.colors.BLUE_500,
                shadow_color=ft.colors.with_opacity(0.3, ft.colors.BLUE_GREY_200)
            ),
            on_click=self.guardar_producto
        )

        self.btn_cancelar = ft.OutlinedButton(
            "Cancelar",
            width=130,
            height=50,
            style=ft.ButtonStyle(
                color=ft.colors.BLUE_GREY_700,
                side=ft.BorderSide(1, ft.colors.BLUE_GREY_300)
            ),
            on_click=self.cancelar_edicion,
            visible=False  # Inicialmente oculto hasta que se edite
        )

        self.btn_actualizar_lista = ft.OutlinedButton(
            "Actualizar Lista",
            width=130,
            height=50,
            style=ft.ButtonStyle(
                color=ft.colors.BLUE_600,
                side=ft.BorderSide(1, ft.colors.BLUE_300)
            ),
            on_click=self.cargar_productos
        )

        # Mensaje de estado
        self.mensaje = ft.Text("", color=ft.Colors.GREEN, size=14)

        # Tabla de productos
        self.tabla_titulo = ft.Text(
            "Listado de Productos",
            size=20,
            weight=ft.FontWeight.BOLD,
            color=ft.colors.BLUE_GREY_800
        )

        # Creamos el DataTable para mostrar los productos con colores más tenues
        self.tabla_productos = ft.DataTable(
            width=550,
            border=ft.border.all(0.5, ft.colors.GREY_300),  # Borde más fino y claro
            border_radius=10,
            vertical_lines=ft.border.BorderSide(0.5, ft.colors.GREY_300),  # Líneas más finas
            horizontal_lines=ft.border.BorderSide(0.5, ft.colors.GREY_300),
            sort_column_index=0,
            sort_ascending=True,
            heading_row_height=50,
            heading_row_color=ft.colors.BLUE_50,  # Color de encabezado más tenue
            data_row_max_height=60,
            data_row_min_height=45,
            column_spacing=5,
            columns=[
                ft.DataColumn(
                    ft.Text("ID", weight=ft.FontWeight.BOLD, color=ft.colors.BLUE_GREY_800),
                    numeric=True
                ),
                ft.DataColumn(
                    ft.Text("Nombre", weight=ft.FontWeight.BOLD, color=ft.colors.BLUE_GREY_800)
                ),
                ft.DataColumn(
                    ft.Text("Código", weight=ft.FontWeight.BOLD, color=ft.colors.BLUE_GREY_800)
                ),
                ft.DataColumn(
                    ft.Text("Precio", weight=ft.FontWeight.BOLD, color=ft.colors.BLUE_GREY_800),
                    numeric=True
                ),
                ft.DataColumn(
                    ft.Text("Categoría", weight=ft.FontWeight.BOLD, color=ft.colors.BLUE_GREY_800)
                ),
                ft.DataColumn(
                    ft.Text("Acciones", weight=ft.FontWeight.BOLD, color=ft.colors.BLUE_GREY_800)
                ),
            ],
            rows=[],  # Inicialmente vacía
        )

        # Contenedor para la tabla con scroll y fondo suave
        self.tabla_container = ft.Container(
            content=self.tabla_productos,
            width=550,
            height=300,
            border=ft.border.all(0.5, ft.colors.GREY_200),
            border_radius=10,
            padding=10,
            bgcolor=ft.colors.WHITE,  # Fondo blanco para la tabla
            shadow=ft.BoxShadow(
                spread_radius=0,
                blur_radius=4,
                color=ft.colors.with_opacity(0.1, ft.colors.BLACK),
                offset=ft.Offset(0, 1)
            )
        )

        # Función para detectar cambio de pestaña
        def tabs_changed(e):
            # Si cambia a la pestaña de productos (índice 1), cargar productos
            if e.control.selected_index == 1:
                self.cargar_productos()

        # Tabs para alternar entre formulario y tabla con estilo mejorado
        self.tabs = ft.Tabs(
            selected_index=0,
            animation_duration=300,
            on_change=tabs_changed,
            indicator_color=ft.colors.BLUE_500,
            divider_color=ft.colors.BLUE_GREY_100,
            tabs=[
                ft.Tab(
                    text="Gestión",
                    content=ft.Container(
                        content=ft.Column(
                            [
                                ft.Container(
                                    content=ft.Text(
                                        "Registro de Producto",
                                        size=24,
                                        weight=ft.FontWeight.BOLD,
                                        color=ft.colors.BLUE_GREY_800
                                    ),
                                    margin=ft.margin.only(bottom=20, top=10)
                                ),
                                self.nombre,
                                self.codigo,
                                self.precio,
                                self.categoria,
                                self.descripcion,
                                ft.Container(
                                    content=ft.Row(
                                        [self.btn_guardar, self.btn_cancelar, self.btn_actualizar_lista],
                                        alignment=ft.MainAxisAlignment.CENTER,
                                        spacing=10
                                    ),
                                    margin=ft.margin.only(top=10, bottom=10)
                                ),
                                self.mensaje
                            ],
                            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                            spacing=10,
                            width=550,
                            scroll=ft.ScrollMode.AUTO
                        ),
                        padding=20,
                        bgcolor=ft.colors.WHITE,
                        border_radius=10,
                        shadow=ft.BoxShadow(
                            spread_radius=0,
                            blur_radius=4,
                            color=ft.colors.with_opacity(0.1, ft.colors.BLACK),
                            offset=ft.Offset(0, 1)
                        )
                    )
                ),
                ft.Tab(
                    text="Productos",
                    content=ft.Container(
                        content=ft.Column(
                            [
                                ft.Container(
                                    content=self.tabla_titulo,
                                    margin=ft.margin.only(top=10, bottom=15)
                                ),
                                self.tabla_container,
                                ft.Container(
                                    content=ft.Row(
                                        [
                                            ft.OutlinedButton(
                                                "Actualizar Lista",
                                                on_click=self.cargar_productos,
                                                width=200,
                                                style=ft.ButtonStyle(
                                                    color=ft.colors.BLUE_600,
                                                    side=ft.BorderSide(1, ft.colors.BLUE_300)
                                                )
                                            )
                                        ],
                                        alignment=ft.MainAxisAlignment.CENTER
                                    ),
                                    margin=ft.margin.only(top=15, bottom=10)
                                )
                            ],
                            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                            spacing=10,
                            width=550,
                            scroll=ft.ScrollMode.AUTO
                        ),
                        padding=20,
                        bgcolor=ft.colors.WHITE,
                        border_radius=10,
                        shadow=ft.BoxShadow(
                            spread_radius=0,
                            blur_radius=4,
                            color=ft.colors.with_opacity(0.1, ft.colors.BLACK),
                            offset=ft.Offset(0, 1)
                        )
                    )
                ),
            ],
            width=600,
            height=750,
        )

        # Agregar contenido a la página
        page.add(self.tabs)

        # Cargar productos al iniciar
        self.cargar_productos()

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
        """Guardar o actualizar producto en la base de datos"""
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

            cursor = conexion.cursor()

            # Verificar si estamos actualizando o creando
            if self.producto_seleccionado_id is not None:
                # Actualizar producto existente
                cursor.execute('''
                    UPDATE productos 
                    SET nombre = %s, codigo = %s, precio = %s, categoria = %s, descripcion = %s 
                    WHERE id = %s
                ''', (
                    self.nombre.value,
                    self.codigo.value,
                    precio,
                    self.categoria.value,
                    self.descripcion.value,
                    self.producto_seleccionado_id
                ))
                self.mensaje.value = "Producto actualizado exitosamente"
                # Restablecer el ID seleccionado
                self.producto_seleccionado_id = None
                # Cambiar el texto del botón de guardar
                self.btn_guardar.text = "Guardar Producto"
                # Ocultar botón de cancelar
                self.btn_cancelar.visible = False
            else:
                # Insertar nuevo producto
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
                self.mensaje.value = "Producto guardado exitosamente"

            conexion.commit()

            # Limpiar campos después de guardar
            self.nombre.value = ""
            self.codigo.value = ""
            self.precio.value = ""
            self.categoria.value = ""
            self.descripcion.value = ""
            self.mensaje.color = ft.Colors.GREEN

            # Cerrar cursor y conexión
            cursor.close()
            conexion.close()

            # Cargar productos para actualizar la tabla
            self.cargar_productos()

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

    def cancelar_edicion(self, e):
        """Cancelar la edición de un producto"""
        # Limpiar campos
        self.nombre.value = ""
        self.codigo.value = ""
        self.precio.value = ""
        self.categoria.value = ""
        self.descripcion.value = ""

        # Restablecer el ID seleccionado
        self.producto_seleccionado_id = None

        # Cambiar el texto del botón de guardar
        self.btn_guardar.text = "Guardar Producto"

        # Ocultar botón de cancelar
        self.btn_cancelar.visible = False

        # Limpiar mensaje
        self.mensaje.value = ""

        # Actualizar la página
        self.nombre.page.update()

    def cargar_productos(self, e=None):
        """Cargar productos desde la base de datos y mostrarlos en la tabla"""
        try:
            # Conectar a la base de datos
            conexion = self.conectar()
            if not conexion:
                raise Exception("No se pudo establecer conexión a la base de datos")

            # Consultar productos
            cursor = conexion.cursor()
            cursor.execute("SELECT id, nombre, codigo, precio, categoria FROM productos ORDER BY id DESC")
            productos = cursor.fetchall()

            # Limpiar filas existentes
            self.tabla_productos.rows.clear()

            # Llenar la tabla con los productos
            for i, producto in enumerate(productos):
                id_prod, nombre, codigo, precio, categoria = producto

                # Formatear el precio para mostrar solo 2 decimales
                precio_formateado = f"${precio:.2f}"

                # Alternar colores para filas (muy suave)
                color_fila = ft.colors.WHITE if i % 2 == 0 else ft.colors.BLUE_50

                # Crear botones con colores más suaves
                btn_editar = ft.IconButton(
                    icon=ft.icons.EDIT_OUTLINED,  # Icono outline es más suave
                    tooltip="Editar",
                    icon_color=ft.colors.BLUE_400,  # Azul más suave
                    icon_size=20,
                    data=id_prod,
                    on_click=self.editar_producto
                )

                btn_eliminar = ft.IconButton(
                    icon=ft.icons.DELETE_OUTLINE,  # Icono outline es más suave
                    tooltip="Eliminar",
                    icon_color=ft.colors.RED_300,  # Rojo más suave
                    icon_size=20,
                    data=id_prod,
                    on_click=self.confirmar_eliminar
                )

                # Crear fila con colores para mejorar legibilidad
                self.tabla_productos.rows.append(
                    ft.DataRow(
                        cells=[
                            ft.DataCell(ft.Text(str(id_prod), color=ft.colors.BLUE_GREY_800)),
                            ft.DataCell(ft.Text(nombre, color=ft.colors.BLUE_GREY_900)),
                            ft.DataCell(ft.Text(codigo, color=ft.colors.BLUE_GREY_800)),
                            ft.DataCell(
                                ft.Text(precio_formateado, color=ft.colors.BLUE_GREY_900, weight=ft.FontWeight.BOLD)),
                            ft.DataCell(ft.Text(categoria, color=ft.colors.BLUE_GREY_800)),
                            ft.DataCell(
                                ft.Row(
                                    [btn_editar, btn_eliminar],
                                    alignment=ft.MainAxisAlignment.CENTER,
                                    spacing=10
                                )
                            ),
                        ],
                        color=color_fila  # Color de fondo alternado para las filas
                    )
                )

            # Cerrar cursor y conexión
            cursor.close()
            conexion.close()

            # Actualizar la interfaz
            self.nombre.page.update()

        except Exception as e:
            print(f"Error al cargar productos: {e}")
            if hasattr(self, 'mensaje'):
                self.mensaje.value = f"Error al cargar productos: {str(e)}"
                self.mensaje.color = ft.Colors.RED
                self.nombre.page.update()

    def editar_producto(self, e):
        """Cargar producto para edición"""
        producto_id = e.control.data  # Obtener el ID del botón

        try:
            # Conectar a la base de datos
            conexion = self.conectar()
            if not conexion:
                raise Exception("No se pudo establecer conexión a la base de datos")

            # Obtener datos del producto
            cursor = conexion.cursor()
            cursor.execute(
                "SELECT nombre, codigo, precio, categoria, descripcion FROM productos WHERE id = %s",
                (producto_id,)
            )
            producto = cursor.fetchone()

            if producto:
                nombre, codigo, precio, categoria, descripcion = producto

                # Cargar datos en el formulario
                self.nombre.value = nombre
                self.codigo.value = codigo
                self.precio.value = str(precio)
                self.categoria.value = categoria
                self.descripcion.value = descripcion if descripcion else ""

                # Guardar ID para actualización
                self.producto_seleccionado_id = producto_id

                # Cambiar texto del botón guardar
                self.btn_guardar.text = "Actualizar"

                # Mostrar botón cancelar
                self.btn_cancelar.visible = True

                # Cambiar a la pestaña de registro
                self.tabs.selected_index = 0

                # Mensaje informativo
                self.mensaje.value = f"Editando producto ID: {producto_id}"
                self.mensaje.color = ft.colors.BLUE_400

            # Cerrar conexión
            cursor.close()
            conexion.close()

            # Actualizar la página
            self.nombre.page.update()

        except Exception as e:
            print(f"Error al cargar producto para edición: {e}")
            self.mensaje.value = f"Error al cargar producto: {str(e)}"
            self.mensaje.color = ft.Colors.RED
            self.nombre.page.update()

    def confirmar_eliminar(self, e):
        """Mostrar diálogo de confirmación para eliminar producto"""
        producto_id = e.control.data  # Obtener el ID del botón

        # Crear diálogo de confirmación con estilo más suave
        dlg_modal = ft.AlertDialog(
            modal=True,
            title=ft.Text(
                "Confirmar eliminación",
                color=ft.colors.BLUE_GREY_800,
                weight=ft.FontWeight.BOLD
            ),
            content=ft.Text(
                f"¿Está seguro que desea eliminar el producto con ID {producto_id}?",
                color=ft.colors.BLUE_GREY_700
            ),
            actions=[
                ft.TextButton(
                    "Cancelar",
                    on_click=lambda x: self.cerrar_dialogo(dlg_modal),
                    style=ft.ButtonStyle(
                        color=ft.colors.BLUE_GREY_600,
                    )
                ),
                ft.TextButton(
                    "Eliminar",
                    on_click=lambda x: self.eliminar_producto(dlg_modal, producto_id),
                    style=ft.ButtonStyle(
                        color=ft.colors.RED_400,
                    )
                ),
            ],
            actions_alignment=ft.MainAxisAlignment.END,
            bgcolor=ft.colors.WHITE,
            content_padding=ft.padding.all(20),
        )

        # Mostrar el diálogo
        self.nombre.page.dialog = dlg_modal
        dlg_modal.open = True
        self.nombre.page.update()

    def cerrar_dialogo(self, dialogo):
        """Cerrar diálogo de confirmación"""
        dialogo.open = False
        self.nombre.page.update()

    def eliminar_producto(self, dialogo, producto_id):
        """Eliminar producto de la base de datos"""
        try:
            # Conectar a la base de datos
            conexion = self.conectar()
            if not conexion:
                raise Exception("No se pudo establecer conexión a la base de datos")

            # Eliminar el producto
            cursor = conexion.cursor()
            cursor.execute("DELETE FROM productos WHERE id = %s", (producto_id,))
            conexion.commit()

            # Cerrar cursor y conexión
            cursor.close()
            conexion.close()

            # Cerrar diálogo
            self.cerrar_dialogo(dialogo)

            # Mensaje de éxito
            self.mensaje.value = "Producto eliminado correctamente"
            self.mensaje.color = ft.Colors.GREEN

            # Recargar productos
            self.cargar_productos()

        except Exception as e:
            print(f"Error al eliminar producto: {e}")
            # Cerrar diálogo
            self.cerrar_dialogo(dialogo)
            # Mostrar mensaje de error
            self.mensaje.value = f"Error al eliminar producto: {str(e)}"
            self.mensaje.color = ft.Colors.RED
            self.nombre.page.update()


def main(page: ft.Page):
    app = ProductoApp(page)


# Ejecutar la aplicación
ft.app(target=main)