import { beforeEach, describe, expect, it, vi } from 'vitest'
import { flushPromises, mount } from '@vue/test-utils'
import { createPinia, setActivePinia } from 'pinia'

import * as api from '@/api/usuarios'
import { ErrorApi } from '@/api/cliente'
import { campo } from '@/__tests__/ayudantes'
import { useSesionStore } from '@/stores/sesion'
import UsuariosView from '../UsuariosView.vue'

vi.mock('@/api/usuarios')

const ADMIN = { id: 1, nombre: 'Admin', correo: 'admin@seva.mx', rol: 'admin', activo: true }
const ANA = { id: 2, nombre: 'Ana', correo: 'ana@seva.mx', rol: 'aduanero', activo: true }

async function montar() {
  const sesion = useSesionStore()
  sesion.token = 'tkn'
  sesion.usuario = ADMIN
  const wrapper = mount(UsuariosView)
  await flushPromises()
  return wrapper
}

function fila(wrapper, nombre) {
  return wrapper.findAll('tbody tr').find((tr) => tr.text().includes(nombre))
}

describe('UsuariosView', () => {
  beforeEach(() => {
    localStorage.clear()
    vi.resetAllMocks()
    setActivePinia(createPinia())
    api.listarUsuarios.mockResolvedValue([ADMIN, ANA])
  })

  it('lista los usuarios y bloquea los cambios sobre el propio admin', async () => {
    const wrapper = await montar()

    expect(wrapper.findAll('tbody tr')).toHaveLength(2)
    const propia = fila(wrapper, 'Admin')
    expect(propia.text()).toContain('(tú)')
    expect(propia.find('select').attributes('disabled')).toBeDefined()
    expect(propia.find('button').attributes('disabled')).toBeDefined()
  })

  it('registra un usuario y recarga la lista', async () => {
    api.crearUsuario.mockResolvedValue({ ...ANA, id: 3, nombre: 'Luis', correo: 'luis@seva.mx' })
    const wrapper = await montar()

    await campo(wrapper, 'Nombre').setValue(' Luis ')
    await campo(wrapper, 'Correo').setValue('luis@seva.mx')
    await campo(wrapper, 'Contraseña inicial').setValue('contrasena-segura')
    await wrapper.find('form').trigger('submit')
    await flushPromises()

    expect(api.crearUsuario).toHaveBeenCalledWith({
      nombre: 'Luis',
      correo: 'luis@seva.mx',
      contrasena: 'contrasena-segura',
      rol: 'aduanero',
    })
    expect(wrapper.find('[role="status"]').text()).toContain('Se registró a Luis')
    expect(api.listarUsuarios).toHaveBeenCalledTimes(2)
  })

  it('valida antes de registrar', async () => {
    const wrapper = await montar()

    await campo(wrapper, 'Contraseña inicial').setValue('corta')
    await wrapper.find('form').trigger('submit')

    expect(api.crearUsuario).not.toHaveBeenCalled()
    expect(wrapper.text()).toContain('Escribe el nombre.')
    expect(wrapper.text()).toContain('Usa al menos 8 caracteres.')
  })

  it('desactiva y cambia el rol de otro usuario', async () => {
    api.actualizarUsuario.mockImplementation(async (id, cambios) => ({ ...ANA, ...cambios }))
    const wrapper = await montar()

    await fila(wrapper, 'Ana').find('button').trigger('click')
    await flushPromises()
    expect(api.actualizarUsuario).toHaveBeenLastCalledWith(2, { activo: false })
    expect(fila(wrapper, 'Ana').text()).toContain('Inactivo')
    expect(fila(wrapper, 'Ana').find('button').text()).toBe('Reactivar')

    await fila(wrapper, 'Ana').find('select').setValue('admin')
    await flushPromises()
    expect(api.actualizarUsuario).toHaveBeenLastCalledWith(2, { rol: 'admin' })
  })

  it('muestra el error de la API', async () => {
    api.crearUsuario.mockRejectedValue(new ErrorApi(409, 'Ya existe un usuario con el correo.'))
    const wrapper = await montar()

    await campo(wrapper, 'Nombre').setValue('Ana')
    await campo(wrapper, 'Correo').setValue('ana@seva.mx')
    await campo(wrapper, 'Contraseña inicial').setValue('contrasena-segura')
    await wrapper.find('form').trigger('submit')
    await flushPromises()

    expect(wrapper.find('[role="alert"]').text()).toBe('Ya existe un usuario con el correo.')
  })
})
