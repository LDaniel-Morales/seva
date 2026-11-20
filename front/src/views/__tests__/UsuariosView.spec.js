import { beforeEach, describe, expect, it, vi } from 'vitest'
import { flushPromises, mount } from '@vue/test-utils'
import { createPinia, setActivePinia } from 'pinia'

import * as api from '@/api/usuarios'
import { ErrorApi } from '@/api/cliente'
import { useAvisosStore } from '@/stores/avisos'
import { useSesionStore } from '@/stores/sesion'
import UsuariosView from '../UsuariosView.vue'

vi.mock('@/api/usuarios')

const ADMIN = { id: 1, nombre: 'Admin', correo: 'admin@seva.mx', rol: 'admin', activo: true }
const ANA = {
  id: 2,
  nombre: 'Ana',
  correo: 'ana@seva.mx',
  rol: 'aduanero',
  activo: true,
  valoraciones: 7,
}

async function montar() {
  const sesion = useSesionStore()
  sesion.token = 'tkn'
  sesion.usuario = ADMIN
  const wrapper = mount(UsuariosView, { attachTo: document.body })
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

  const boton = (base, texto) => base.findAll('button').find((b) => b.text() === texto)
  const dialogo = () => document.body.querySelector('[role="alertdialog"], [role="dialog"]')
  const botonEn = (raiz, texto) =>
    [...raiz.querySelectorAll('button')].find((b) => b.textContent.trim() === texto)

  it('lista nombre y correo, rol, estado y valoraciones; el propio admin no se edita', async () => {
    const wrapper = await montar()

    expect(wrapper.text()).toContain('2 usuarios, 2 activos')
    const ana = fila(wrapper, 'Ana')
    expect(ana.text()).toContain('ana@seva.mx')
    expect(ana.text()).toContain('Activo')
    expect(ana.find('.numero').text()).toBe('7')
    expect(ana.find('select').element.value).toBe('aduanero')

    const admin = fila(wrapper, 'admin@seva.mx')
    expect(admin.find('.numero').text()).toBe('No aplica')
    expect(admin.text()).toContain('Sesión actual')
    expect(admin.find('select').exists()).toBe(false)
    wrapper.unmount()
  })

  it('crea un usuario desde el panel lateral', async () => {
    const avisos = useAvisosStore()
    api.crearUsuario.mockResolvedValue({ ...ANA, id: 3, nombre: 'Luis', correo: 'luis@seva.mx' })
    const wrapper = await montar()

    await boton(wrapper, 'Nuevo usuario').trigger('click')
    const panel = document.body.querySelector('[role="dialog"]')
    expect(panel.textContent).toContain('Nuevo usuario')
    const escribir = async (etiqueta, valor) => {
      const label = [...panel.querySelectorAll('label')].find((l) =>
        l.textContent.startsWith(etiqueta),
      )
      const input = panel.querySelector(`#${CSS.escape(label.htmlFor)}`)
      input.value = valor
      input.dispatchEvent(new Event('input'))
      await flushPromises()
    }
    await escribir('Nombre completo', ' Luis ')
    await escribir('Correo electrónico', 'luis@seva.mx')
    await escribir('Contraseña temporal', 'temporal123')
    botonEn(panel, 'Administrador').click()
    await flushPromises()
    panel.querySelector('form').dispatchEvent(new Event('submit'))
    await flushPromises()

    expect(api.crearUsuario).toHaveBeenCalledWith({
      nombre: 'Luis',
      correo: 'luis@seva.mx',
      contrasena: 'temporal123',
      rol: 'admin',
    })
    expect(avisos.texto).toBe('Usuario Luis creado')
    expect(document.body.querySelector('[role="dialog"]')).toBeNull()
    expect(api.listarUsuarios).toHaveBeenCalledTimes(2)
    wrapper.unmount()
  })

  it('valida antes de crear', async () => {
    const wrapper = await montar()
    await boton(wrapper, 'Nuevo usuario').trigger('click')
    const panel = document.body.querySelector('[role="dialog"]')
    panel.querySelector('form').dispatchEvent(new Event('submit'))
    await flushPromises()

    expect(api.crearUsuario).not.toHaveBeenCalled()
    expect(panel.textContent).toContain('Escriba el nombre completo.')
    expect(panel.textContent).toContain('Use al menos 8 caracteres.')
    wrapper.unmount()
  })

  it('desactiva con confirmación y activa sin ella', async () => {
    const avisos = useAvisosStore()
    api.actualizarUsuario.mockResolvedValueOnce({ ...ANA, activo: false, valoraciones: undefined })
    const wrapper = await montar()

    await boton(fila(wrapper, 'Ana'), 'Desactivar').trigger('click')
    expect(dialogo().textContent).toContain(
      'Ya no podrá iniciar sesión. Sus valoraciones se conservan.',
    )
    botonEn(dialogo(), 'Desactivar').click()
    await flushPromises()

    expect(api.actualizarUsuario).toHaveBeenCalledWith(2, { activo: false })
    expect(fila(wrapper, 'Ana').text()).toContain('Inactivo')
    expect(fila(wrapper, 'Ana').find('.numero').text()).toBe('7')
    expect(avisos.texto).toBe('Ana se desactivó')

    api.actualizarUsuario.mockResolvedValueOnce({ ...ANA, activo: true })
    await boton(fila(wrapper, 'Ana'), 'Activar').trigger('click')
    await flushPromises()
    expect(api.actualizarUsuario).toHaveBeenLastCalledWith(2, { activo: true })
    expect(avisos.texto).toBe('Ana se activó')
    wrapper.unmount()
  })

  it('cambia el rol desde la tabla', async () => {
    api.actualizarUsuario.mockResolvedValue({ ...ANA, rol: 'admin' })
    const wrapper = await montar()

    await fila(wrapper, 'Ana').find('select').setValue('admin')
    await flushPromises()

    expect(api.actualizarUsuario).toHaveBeenCalledWith(2, { rol: 'admin' })
    wrapper.unmount()
  })

  it('muestra el error de la API', async () => {
    api.listarUsuarios.mockRejectedValue(new ErrorApi(500, 'No se pudo cargar.'))
    const wrapper = await montar()
    expect(wrapper.text()).toContain('No se pudo cargar.')
    wrapper.unmount()
  })
})
