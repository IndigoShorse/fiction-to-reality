import { defineStore } from 'pinia'
import { ROOT } from '../data/lab/root'
import { MAGE } from '../data/lab/mage'
import { PHYS } from '../data/lab/phys'

export const useLab = defineStore('lab', {
  state: () => ({
    root: structuredClone(ROOT),
    mage: structuredClone(MAGE),
    phys: structuredClone(PHYS),
  }),
  getters: {
    entries: state => ({ ...state.mage, ...state.phys }),
  },
})
