<template>
  <div class="filter-bar">
    <v-row align="center" class="ga-2" no-gutters>
      <!-- Island Filter -->
      <v-col cols="auto" class="filter-col" style="flex: 1 1 0; min-width: 180px;">
        <v-select
          v-model="localFilters.islands"
          :items="islands"
          item-title="name"
          item-value="id"
          :label="$t('filters.island')"
          multiple
          chips
          closable-chips
          variant="outlined"
          density="default"
          prepend-inner-icon="mdi-map"
          hide-details
        />
      </v-col>

      <!-- Event Type Filter -->
      <v-col cols="auto" class="filter-col" style="flex: 1 1 0; min-width: 200px;">
        <v-select
          v-model="localFilters.eventTypes"
          :items="eventTypes"
          item-title="name"
          item-value="id"
          :label="$t('filters.eventType')"
          multiple
          chips
          closable-chips
          variant="outlined"
          density="default"
          prepend-inner-icon="mdi-tag"
          hide-details
        />
      </v-col>

      <!-- Date Range Picker - Start Date -->
      <v-col cols="auto" class="filter-col" style="flex: 0 0 170px;">
        <ClientOnly>
          <v-menu
            v-model="startDatePickerOpen"
            :close-on-content-click="false"
            location="bottom"
          >
            <template v-slot:activator="{ props: menuProps }">
              <v-text-field
                v-model="formattedStartDate"
                :label="$t('filters.date') || 'Date'"
                prepend-inner-icon="mdi-calendar"
                readonly
                variant="outlined"
                density="default"
                v-bind="menuProps"
                hide-details
                class="date-input-field"
              />
            </template>
            <v-card class="date-picker-card">
              <v-date-picker
                v-model="localFilters.dateRange.start"
                color="primary"
                elevation="0"
                :min-date="new Date('2024-01-01').toISOString().split('T')[0]"
                @update:model-value="handleStartDateUpdate"
              />
              <v-card-actions class="justify-space-between">
                <v-btn
                  variant="text"
                  color="error"
                  @click="clearStartDate"
                  :disabled="!localFilters.dateRange.start"
                >
                  {{ $t('filters.clear') || 'Clear' }}
                </v-btn>
                <v-btn
                  variant="text"
                  @click="startDatePickerOpen = false"
                >
                  {{ $t('common.close') || 'Close' }}
                </v-btn>
              </v-card-actions>
            </v-card>
          </v-menu>
          <template #fallback>
            <v-text-field
              :label="$t('filters.date') || 'Date'"
              prepend-inner-icon="mdi-calendar"
              readonly
              variant="outlined"
              density="compact"
              hide-details
              :model-value="formattedStartDate"
            />
          </template>
        </ClientOnly>
      </v-col>

      <!-- Date Range Picker - End Date -->
      <v-col cols="auto" class="filter-col" style="flex: 0 0 170px;">
        <ClientOnly>
          <v-menu
            v-model="endDatePickerOpen"
            :close-on-content-click="false"
            location="bottom"
          >
            <template v-slot:activator="{ props: menuProps }">
              <v-text-field
                v-model="formattedEndDate"
                :label="($t('filters.to') || 'To') + ' (optional)'"
                prepend-inner-icon="mdi-calendar-end"
                readonly
                variant="outlined"
                density="default"
                v-bind="menuProps"
                hide-details
                :disabled="!localFilters.dateRange.start"
                class="date-input-field"
              />
            </template>
            <v-card class="date-picker-card">
              <v-date-picker
                v-model="localFilters.dateRange.end"
                color="primary"
                elevation="0"
                :min="localFilters.dateRange.start || new Date('2024-01-01').toISOString().split('T')[0]"
                @update:model-value="handleEndDateUpdate"
              />
              <v-card-actions class="justify-space-between">
                <v-btn
                  variant="text"
                  color="error"
                  @click="clearEndDate"
                  :disabled="!localFilters.dateRange.end"
                >
                  {{ $t('filters.clear') || 'Clear' }}
                </v-btn>
                <v-btn
                  variant="text"
                  @click="endDatePickerOpen = false"
                >
                  {{ $t('common.close') || 'Close' }}
                </v-btn>
              </v-card-actions>
            </v-card>
          </v-menu>
          <template #fallback>
            <v-text-field
              :label="($t('filters.to') || 'To') + ' (optional)'"
              prepend-inner-icon="mdi-calendar-end"
              readonly
              variant="outlined"
              density="compact"
              hide-details
              :model-value="formattedEndDate"
              :disabled="!localFilters.dateRange.start"
            />
          </template>
        </ClientOnly>
      </v-col>

      <!-- Clear Filters -->
      <v-col cols="auto" class="clear-col">
        <v-btn
          @click="clearAllFilters"
          color="primary"
          variant="flat"
          density="default"
          size="default"
          class="clear-btn-modern"
        >
          <v-icon start size="18">mdi-filter-remove</v-icon>
          {{ $t('filters.clear') || 'Clear All' }}
        </v-btn>
      </v-col>
    </v-row>
  </div>
</template>

<script setup lang="ts">
import { ref, watch, computed } from 'vue'

interface Props {
  islands: Array<{ id: string; name_en: string; name_es: string }>
  eventTypes: Array<{ id: string; name_en: string; name_es: string }>
}

const props = defineProps<Props>()
const emit = defineEmits<{
  'update-filters': [filters: {
    islands: string[]
    eventTypes: string[]
    dateRange: { start: string | null; end: string | null }
  }]
  'clear-all': []
}>()

const { $i18n } = useNuxtApp()
const locale = computed(() => $i18n.locale.value)

const startDatePickerOpen = ref(false)
const endDatePickerOpen = ref(false)

const localFilters = ref({
  islands: [] as string[],
  eventTypes: [] as string[],
  dateRange: {
    start: null as string | null,
    end: null as string | null,
  },
})

const islands = computed(() =>
  props.islands.map(island => ({
    id: island.id,
    name: locale.value === 'es' ? island.name_es : island.name_en,
  }))
)

const eventTypes = computed(() =>
  props.eventTypes.map(type => ({
    id: type.id,
    name: locale.value === 'es' ? type.name_es : type.name_en,
  }))
)

const formattedStartDate = computed({
  get: () => {
    if (!localFilters.value.dateRange.start) return ''
    return formatDateDisplay(localFilters.value.dateRange.start)
  },
  set: () => {} // Read-only
})

const formattedEndDate = computed({
  get: () => {
    if (!localFilters.value.dateRange.end) return ''
    return formatDateDisplay(localFilters.value.dateRange.end)
  },
  set: () => {} // Read-only
})

// Handle date updates and emit filter changes
const handleStartDateUpdate = (value: any) => {
  if (value) {
    let dateStr = ''
    
    // Handle different date picker return formats
    if (Array.isArray(value)) {
      dateStr = value[0] || ''
    } else if (value instanceof Date) {
      dateStr = formatDateToString(value)
    } else if (typeof value === 'string') {
      // If already in YYYY-MM-DD format, use it directly
      if (value.match(/^\d{4}-\d{2}-\d{2}$/)) {
        dateStr = value
      } else {
        dateStr = formatDateToString(value)
      }
    } else {
      dateStr = formatDateToString(value)
    }
    
    localFilters.value.dateRange.start = dateStr
    // If end date is before start date, clear it
    if (localFilters.value.dateRange.end && localFilters.value.dateRange.end < dateStr) {
      localFilters.value.dateRange.end = null
    }
    // Emit immediately when first date is selected
    emitFilters()
    // Close picker after selection
    startDatePickerOpen.value = false
  } else {
    // If cleared, emit filters to remove date filter
    localFilters.value.dateRange.start = null
    emitFilters()
  }
}

const handleEndDateUpdate = (value: any) => {
  if (value) {
    const dateStr = formatDateToString(value)
    localFilters.value.dateRange.end = dateStr
    // Emit immediately when end date is selected
    emitFilters()
    // Close picker after selection
    endDatePickerOpen.value = false
  } else {
    emitFilters()
  }
}

const emitFilters = () => {
  const filtersToEmit = {
    islands: [...localFilters.value.islands],
    eventTypes: [...localFilters.value.eventTypes],
    dateRange: {
      start: localFilters.value.dateRange.start ? String(localFilters.value.dateRange.start) : null,
      end: localFilters.value.dateRange.end ? String(localFilters.value.dateRange.end) : null,
    },
  }
  emit('update-filters', filtersToEmit)
}

const clearStartDate = () => {
  localFilters.value.dateRange.start = null
  // Also clear end date if start is cleared
  localFilters.value.dateRange.end = null
  emitFilters()
}

const clearEndDate = () => {
  localFilters.value.dateRange.end = null
  emitFilters()
}

const formatDateDisplay = (dateString: string | null | Date | string[]) => {
  if (!dateString) return ''
  
  // Handle different date formats
  let dateStr: string = ''
  
  if (Array.isArray(dateString)) {
    dateStr = dateString[0] ?? ''
  } else if (dateString instanceof Date) {
    dateStr = dateString.toISOString().split('T')[0] ?? ''
  } else if (typeof dateString === 'string') {
    dateStr = dateString
  } else {
    return String(dateString)
  }
  
  if (!dateStr) return ''
  
  // If it's already in YYYY-MM-DD format, format it nicely
  if (typeof dateStr === 'string' && dateStr.match(/^\d{4}-\d{2}-\d{2}$/)) {
    const date = new Date(dateStr + 'T00:00:00')
    if (!isNaN(date.getTime())) {
      return date.toLocaleDateString(undefined, {
        year: 'numeric',
        month: 'short',
        day: 'numeric'
      })
    }
  }
  
  // Try to parse as date
  const date = new Date(dateStr)
  if (!isNaN(date.getTime())) {
    return date.toLocaleDateString(undefined, {
      year: 'numeric',
      month: 'short',
      day: 'numeric'
    })
  }
  
  // Fallback: return as-is if can't parse
  return String(dateStr)
}

const formatDateToString = (date: Date | string | null): string => {
  if (!date) return ''
  if (date instanceof Date) {
    const year = date.getFullYear()
    const month = String(date.getMonth() + 1).padStart(2, '0')
    const day = String(date.getDate()).padStart(2, '0')
    return `${year}-${month}-${day}`
  }
  return String(date)
}

const clearAllFilters = () => {
  localFilters.value = {
    islands: [],
    eventTypes: [],
    dateRange: { start: null, end: null },
  }
  emitFilters() // Emit the cleared filters
  emit('clear-all') // Emit clear-all event for parent
  startDatePickerOpen.value = false
  endDatePickerOpen.value = false
}

defineExpose({
  clearAllFilters
})

watch(
  () => [localFilters.value.islands, localFilters.value.eventTypes],
  () => {
    // Only emit for islands and eventTypes changes
    // Date range is handled separately via applyDateRange
    emit('update-filters', {
      islands: localFilters.value.islands,
      eventTypes: localFilters.value.eventTypes,
      dateRange: localFilters.value.dateRange,
    })
  },
  { deep: true }
)
</script>

<style scoped>
.filter-bar {
  width: 100%;
}

.filter-bar :deep(.v-row) {
  flex-wrap: nowrap;
  align-items: center;
}

.filter-col {
  padding-right: 12px !important;
}

.clear-col {
  padding-left: 12px !important;
  padding-right: 0 !important;
  flex: 0 0 auto;
  width: auto;
  display: flex;
  align-items: center;
  justify-content: center;
}

:deep(.v-field) {
  background-color: #fafafa;
  transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
  border-radius: 12px;
  border: 1px solid rgba(0, 0, 0, 0.1);
}

:deep(.v-field:hover) {
  background-color: white;
  box-shadow: 0 2px 8px rgba(0, 51, 160, 0.1);
  border-color: rgba(0, 51, 160, 0.2);
}

:deep(.v-field--focused) {
  background-color: white;
  box-shadow: 0 4px 12px rgba(0, 51, 160, 0.15);
  border-color: #0033A0;
}

:deep(.v-select .v-field__input),
:deep(.v-text-field .v-field__input) {
  font-weight: 500;
  color: #1a1a1a;
  font-size: 13px;
}

/* Ensure all filter inputs have the same height */
:deep(.v-select .v-field),
:deep(.v-text-field .v-field),
.date-input-field :deep(.v-field) {
  min-height: 48px !important;
  font-size: 14px !important;
}

.date-input-field :deep(.v-field__input) {
  padding: 6px 14px 6px 10px !important;
  font-size: 14px !important;
  min-height: 48px !important;
  line-height: 1.4 !important;
}

/* Ensure dropdown inputs also have consistent padding */
:deep(.v-select .v-field__input) {
  padding: 6px 14px 6px 10px !important;
  font-size: 14px !important;
  min-height: 48px !important;
  line-height: 1.4 !important;
}

:deep(.v-chip) {
  font-weight: 500;
  font-size: 11px;
  height: 22px;
  border-radius: 6px;
}

:deep(.v-chip--closable .v-chip__close) {
  margin-inline-start: 4px;
  margin-inline-end: -4px;
}

.clear-btn-modern,
.clear-btn-modern.v-btn,
.clear-btn-modern.v-btn.v-btn--variant-flat,
.clear-btn-modern.v-btn.v-btn--variant-flat.v-btn--density-default {
  background-color: #0033A0 !important;
  color: white !important;
  font-weight: 600 !important;
  text-transform: none !important;
  letter-spacing: 0.5px !important;
  border-radius: 12px !important;
  transition: all 0.2s ease !important;
  outline: none !important;
  border: none !important;
  box-shadow: 0 2px 8px rgba(0, 51, 160, 0.2) !important;
  min-width: 100px !important;
  height: 40px !important;
}

.clear-btn-modern:hover,
.clear-btn-modern.v-btn:hover,
.clear-btn-modern.v-btn.v-btn--variant-flat:hover {
  background-color: #0033A0 !important;
  color: white !important;
  box-shadow: 0 4px 12px rgba(0, 51, 160, 0.3) !important;
  transform: translateY(-1px) !important;
}

.clear-btn-modern :deep(.v-icon),
.clear-btn-modern.v-btn :deep(.v-icon),
.clear-btn-modern :deep(.v-btn__content),
.clear-btn-modern.v-btn :deep(.v-btn__content) {
  color: white !important;
}

.clear-btn-modern:hover {
  box-shadow: 0 4px 12px rgba(0, 51, 160, 0.3) !important;
  transform: translateY(-1px);
  outline: none !important;
  border: none !important;
}

.clear-btn-modern:focus {
  outline: none !important;
  border: none !important;
}

.date-picker-card {
  overflow: hidden;
  border-radius: 12px;
}
</style>
