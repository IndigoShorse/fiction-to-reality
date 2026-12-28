export interface LabAuth {
  email: string
  name: string
  registered?: boolean
  guest?: boolean
}

export interface LabSection {
  num: string
  title: string
  body: string
  refs: string[]
}

export interface LabEntry {
  short: string
  full: string
  tz: string | null
}

export type LabEntries = Record<string, LabEntry>
export type SuggestionPosition = 'top' | 'bottom'
export type SuggestionType = 'fix' | 'explain' | 'limit' | 'new-thesis'

export interface SuggestionTarget {
  ref: string
  label: string
  position?: SuggestionPosition
}

export interface LabSuggestion {
  ref: string
  type: SuggestionType
  text: string
  ts: number
  position?: SuggestionPosition
}
