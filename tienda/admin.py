from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import Cliente, Autor, Categoria, Libro, Orden, DetalleOrden

class ClienteAdmin(UserAdmin):
    model = Cliente
    fieldsets = UserAdmin.fieldsets + (
        (None, {'fields': ('telefono', 'direccion')}),
    )
    add_fieldsets = UserAdmin.add_fieldsets + (
        (None, {'fields': ('telefono', 'direccion')}),
    )

class DetalleOrdenInline(admin.TabularInline):
    model = DetalleOrden
    extra = 0

class OrdenAdmin(admin.ModelAdmin):
    list_display = ('id', 'cliente', 'fecha_orden', 'total', 'estado')
    list_filter = ('estado', 'fecha_orden')
    inlines = [DetalleOrdenInline]

class LibroAdmin(admin.ModelAdmin):
    list_display = ('titulo', 'autor', 'categoria', 'precio', 'stock')
    list_filter = ('categoria', 'autor')
    search_fields = ('titulo', 'autor__nombre')

admin.site.register(Cliente, ClienteAdmin)
admin.site.register(Autor)
admin.site.register(Categoria)
admin.site.register(Libro, LibroAdmin)
admin.site.register(Orden, OrdenAdmin)