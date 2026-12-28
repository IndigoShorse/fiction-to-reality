<script setup lang="ts">
import { useLab } from '../../stores/lab'
import type { SuggestionPosition, SuggestionTarget } from '../../types/lab'
import labCss from '../../assets/css/lab.css?raw'

definePageMeta({ layout: 'lab' })
useHead({ title: 'Gap Research Lab — Blueprint', htmlAttrs: { lang: 'ru' }, style: [{ innerHTML: labCss }] })

const activeTab = ref('left')
const highlighted = ref<string[]>([])
const reference = ref<string | null>(null)
const suggestion = ref<SuggestionTarget | null>(null)
const { auth, authOpen, setAuth } = useLabAuth()
const lab = useLab()
const selectedEntry = computed(() => reference.value ? lab.entries[reference.value] : undefined)

function openReference(key: string) { if (lab.entries[key]) reference.value = key }
function openSuggestion(ref: string, label: string, position?: SuggestionPosition) {
  reference.value = null
  suggestion.value = { ref, label, position }
}
function openLogin() { suggestion.value = null; authOpen.value = true }
</script>

<template>
  <div>
    <div class="tabs">
      <button v-for="tab in [{ id: 'left', label: 'Магиовед' }, { id: 'center', label: 'Корневой' }, { id: 'right', label: 'Физик' }]" :key="tab.id" :class="{ active: activeTab === tab.id }" @click="activeTab = tab.id">{{ tab.label }}</button>
    </div>
    <div class="layout">
      <LabReferenceList title="Справочник магиоведа" :entries="lab.mage" :highlighted="highlighted" :active="activeTab === 'left'" @open="openReference" />
      <LabRootDocument :sections="lab.root" :active="activeTab === 'center'" @highlight="highlighted = $event" @open="openReference" @suggest="openSuggestion" />
      <LabReferenceList title="Справочник физика" :entries="lab.phys" :highlighted="highlighted" :active="activeTab === 'right'" @open="openReference" />
    </div>
    <LabReferenceModal v-if="reference && selectedEntry" :reference="reference" :entry="selectedEntry" @close="reference = null" @suggest="openSuggestion" />
    <LabSuggestModal v-if="suggestion" :target="suggestion" :auth="auth" @close="suggestion = null" @login="openLogin" @guest="setAuth({ email: '', name: 'гость', guest: true })" />
  </div>
</template>
