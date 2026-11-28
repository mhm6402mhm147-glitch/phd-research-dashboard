import { useEffect, useRef, type FormEvent } from 'react'
import { X } from 'lucide-react'
import type { Translate } from './locale'

export interface Field {
  name: string
  label: string
  type?: 'number' | 'date' | 'textarea' | 'select' | 'suggest'
  options?: readonly string[]
  value?: string | number
  required?: boolean
  min?: number
  max?: number
}

export interface EditorState {
  title: string
  fields: Field[]
  save: (values: FormData) => void
}

export default function Editor({ editor, close, t }: { editor: EditorState; close: () => void; t: Translate }) {
  const ref = useRef<HTMLDialogElement>(null)
  useEffect(() => {
    const dialog = ref.current
    const previous = document.activeElement
    dialog?.showModal()
    return () => {
      dialog?.close()
      if (previous instanceof HTMLElement && !dialog?.contains(previous)) previous.focus()
    }
  }, [])

  function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()
    const form = event.currentTarget
    for (const field of editor.fields) {
      const control = form.elements.namedItem(field.name)
      if (field.required && (control instanceof HTMLInputElement || control instanceof HTMLTextAreaElement) && !control.value.trim()) {
        control.setCustomValidity('Enter a value for ' + field.label.toLowerCase() + '.')
        control.reportValidity()
        return
      }
    }
    editor.save(new FormData(form))
    close()
  }

  return <dialog ref={ref} onCancel={close} aria-labelledby="editor-title">
    <form onSubmit={submit}>
      <div className="modal-header"><h2 id="editor-title">{t(editor.title)}</h2>
        <button type="button" className="icon-button" aria-label={t("Close")} onClick={close}><X size={20} /></button>
      </div>
      <div className="form-grid">
        {editor.fields.map(field => <label key={field.name} className={field.type === 'textarea' || field.name === 'title' ? 'wide' : ''}>
          <span>{t(field.label)}</span>
          {field.type === 'textarea'
            ? <textarea name={field.name} rows={3} defaultValue={field.value} required={field.required} onInput={event => event.currentTarget.setCustomValidity('')} />
            : field.type === 'select'
              ? <select name={field.name} defaultValue={field.value}>{field.options?.map(option => <option key={option} value={option}>{t(option)}</option>)}</select>
              : <>
                <input name={field.name} type={field.type === 'suggest' ? 'text' : field.type ?? 'text'}
                  list={field.type === 'suggest' ? field.name + '-options' : undefined}
                  defaultValue={field.value} min={field.min} max={field.max} required={field.required}
                  onInput={event => event.currentTarget.setCustomValidity('')} />
                {field.type === 'suggest' && <datalist id={field.name + '-options'}>{field.options?.map(option => <option key={option} value={option} />)}</datalist>}
              </>}
        </label>)}
      </div>
      <div className="modal-actions"><button type="button" className="button" onClick={close}>{t("Cancel")}</button><button className="button primary" type="submit">{t("Save changes")}</button></div>
    </form>
  </dialog>
}
