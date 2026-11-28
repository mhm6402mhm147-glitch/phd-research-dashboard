import catalog from './locale_catalog.json'

export type Language = keyof typeof catalog.languages
export type Translate = (phrase: string) => string
export const languages = catalog.languages
export const LANGUAGE_KEY = 'phd-research-dashboard:language'
const strings: Partial<Record<Language, Record<string, string>>> = catalog.strings

export function readLanguage(): Language {
  try {
    const value = localStorage.getItem(LANGUAGE_KEY)
    return value && Object.hasOwn(languages, value) ? value as Language : 'en'
  } catch {
    return 'en'
  }
}

export function translation(language: Language): Translate {
  return phrase => strings[language]?.[phrase] ?? phrase
}
