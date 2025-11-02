<template>
  <div class="events-page">
    <!-- Header Bar -->
    <v-app-bar color="primary" elevation="2" class="header-bar" height="80">
      <v-container class="d-flex align-center pa-0 px-4 px-md-8" style="max-width: 1400px">
        <div class="header-brand-container">
          <v-icon color="white" size="32" class="palm-icon-header">mdi-palm-tree</v-icon>
          <v-toolbar-title class="header-title-text">
            {{ $t('app.title') }}
          </v-toolbar-title>
        </div>
        <v-spacer />
        <v-select
          :model-value="$i18n.locale.value"
          :items="[
            { title: 'English', value: 'en' },
            { title: 'Español', value: 'es' }
          ]"
          @update:model-value="switchLocale"
          variant="outlined"
          density="compact"
          hide-details
          class="locale-dropdown"
          style="max-width: 140px;"
        >
          <template v-slot:prepend-inner>
            <v-icon size="20">mdi-translate</v-icon>
          </template>
        </v-select>
      </v-container>
    </v-app-bar>

    <!-- Filters Section -->
    <div class="filters-section">
      <FilterBar
        ref="filterBarRef"
        :islands="islands"
        :event-types="eventTypes"
        @update-filters="handleFilterUpdate"
        @clear-all="clearFilters"
      />
    </div>

    <!-- Main Content -->
    <v-container class="main-content">
      <!-- View Toggle and Event Count -->
      <div class="d-flex justify-space-between align-center mb-8 mt-4">
        <div class="event-count-display">
          <span class="event-count-number">{{ filteredEvents.length }}</span>
          <span class="event-count-label">
            {{ filteredEvents.length === 1 ? $t('events.event') : $t('events.events') }}
          </span>
        </div>
        <div class="view-toggle-modern">
          <v-btn
            :variant="viewMode === 'list' ? 'flat' : 'text'"
            :color="viewMode === 'list' ? 'primary' : 'grey-darken-1'"
            size="large"
            @click="viewMode = 'list'"
            class="view-btn"
            :class="{ 'view-active': viewMode === 'list' }"
          >
            <v-icon start size="20">mdi-view-module</v-icon>
            {{ $t('views.list') }}
          </v-btn>
          <v-btn
            :variant="viewMode === 'calendar' ? 'flat' : 'text'"
            :color="viewMode === 'calendar' ? 'primary' : 'grey-darken-1'"
            size="large"
            @click="viewMode = 'calendar'"
            class="view-btn"
            :class="{ 'view-active': viewMode === 'calendar' }"
          >
            <v-icon start size="20">mdi-calendar</v-icon>
            {{ $t('views.calendar') }}
          </v-btn>
        </div>
      </div>

      <v-progress-linear
        v-if="loading"
        indeterminate
        color="primary"
        class="mb-6"
      />

      <!-- Calendar View -->
      <section v-if="viewMode === 'calendar'" class="calendar-section">
        <CalendarView
          :events="filteredEvents"
          :loading="loading"
        />
      </section>

      <!-- List View -->
      <section v-else class="events-section">
        <div v-if="!loading && filteredEvents.length === 0" class="empty-state">
          <div class="empty-state-content">
            <v-icon size="120" color="grey-lighten-1" class="mb-6">mdi-calendar-remove-outline</v-icon>
            <h3 class="text-h5 font-weight-bold mb-2">{{ $t('events.noEvents') }}</h3>
            <p class="text-body-1 text-grey-darken-1 mb-8">
              {{ $t('events.noEventsDescription') || 'Try adjusting your filters to see more events' }}
            </p>
            <v-btn
              @click="clearFilters"
              color="primary"
              variant="outlined"
              size="large"
              prepend-icon="mdi-filter-remove"
            >
              Clear All Filters
            </v-btn>
          </div>
        </div>

        <v-row v-else class="events-grid">
          <v-col
            v-for="event in filteredEvents"
            :key="event.id"
            cols="12"
            sm="6"
            md="4"
            lg="3"
            class="event-col"
          >
            <EventCard :event="event" />
          </v-col>
        </v-row>
      </section>
    </v-container>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted } from 'vue'
import { useSupabase } from '~/composables/useSupabase'
import type { Database } from '~/types/database'

type Event = Database['public']['Tables']['events']['Row']
type Island = Database['public']['Tables']['islands']['Row']
type EventType = Database['public']['Tables']['event_types']['Row']

const { $i18n } = useNuxtApp()
const { supabase } = useSupabase()

const viewMode = ref<'calendar' | 'list'>('list')
const loading = ref(false)
const events = ref<Event[]>([])
const islands = ref<Island[]>([])
const eventTypes = ref<EventType[]>([])

// Filters
const selectedIslands = ref<string[]>([])
const selectedEventTypes = ref<string[]>([])
const dateRange = ref<{ start: string | null; end: string | null }>({
  start: null,
  end: null,
})

const filteredEvents = computed(() => {
  let filtered = [...events.value]

  // Filter by islands
  if (selectedIslands.value.length > 0) {
    filtered = filtered.filter(event =>
      event.island && selectedIslands.value.includes(event.island)
    )
  }

  // Filter by event types
  if (selectedEventTypes.value.length > 0) {
    filtered = filtered.filter(event =>
      event.event_type && selectedEventTypes.value.includes(event.event_type)
    )
  }

  // Filter by date range
  if (dateRange.value.start && dateRange.value.end) {
    // Both dates selected: show events in the range (inclusive)
    const startDateStr = String(dateRange.value.start).substring(0, 10)
    const endDateStr = String(dateRange.value.end).substring(0, 10)
    
    filtered = filtered.filter(event => {
      // Handle different date formats from Supabase
      let eventDateStr = ''
      
      if (typeof event.date_start === 'string') {
        eventDateStr = event.date_start.split('T')[0].split(' ')[0]
      } else if (event.date_start instanceof Date) {
        const d = event.date_start
        eventDateStr = `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}-${String(d.getDate()).padStart(2, '0')}`
      } else {
        eventDateStr = String(event.date_start).split('T')[0].split(' ')[0]
      }
      
      // Ensure we only have the date part (YYYY-MM-DD)
      if (eventDateStr.length > 10) {
        eventDateStr = eventDateStr.substring(0, 10)
      }
      
      // Event date must be >= start AND <= end
      return eventDateStr >= startDateStr && eventDateStr <= endDateStr
    })
  } else if (dateRange.value.start) {
    // Only start date selected: show ONLY events on that exact date
    const startDateStr = String(dateRange.value.start).substring(0, 10)
    
    filtered = filtered.filter(event => {
      // Handle different date formats from Supabase
      let eventDateStr = ''
      
      if (typeof event.date_start === 'string') {
        eventDateStr = event.date_start.split('T')[0].split(' ')[0]
      } else if (event.date_start instanceof Date) {
        const d = event.date_start
        eventDateStr = `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}-${String(d.getDate()).padStart(2, '0')}`
      } else {
        eventDateStr = String(event.date_start).split('T')[0].split(' ')[0]
      }
      
      // Ensure we only have the date part (YYYY-MM-DD)
      if (eventDateStr.length > 10) {
        eventDateStr = eventDateStr.substring(0, 10)
      }
      
      // Exact date match
      return eventDateStr === startDateStr
    })
  }
  // If no date is selected, show all events

  // Sort by date
  return filtered.sort((a, b) =>
    new Date(a.date_start).getTime() - new Date(b.date_start).getTime()
  )
})

const handleFilterUpdate = (filters: {
  islands: string[]
  eventTypes: string[]
  dateRange: { start: string | null; end: string | null }
}) => {
  selectedIslands.value = filters.islands
  selectedEventTypes.value = filters.eventTypes
  dateRange.value = { ...filters.dateRange } // Create new object to ensure reactivity
}

const switchLocale = (locale: string) => {
  $i18n.setLocale(locale)
}

const clearFilters = () => {
  selectedIslands.value = []
  selectedEventTypes.value = []
  dateRange.value = { start: null, end: null }
}

const fetchEvents = async () => {
  loading.value = true
  try {
    const { data, error } = await supabase
      .from('events')
      .select('*')
      .order('date_start', { ascending: true })

    if (error) throw error
    events.value = data || []
  } catch (error) {
    console.error('Error fetching events:', error)
  } finally {
    loading.value = false
  }
}

const fetchIslands = async () => {
  try {
    const { data, error } = await supabase
      .from('islands')
      .select('*')
      .order('name_en')

    if (error) throw error
    islands.value = data || []
  } catch (error) {
    console.error('Error fetching islands:', error)
  }
}

const fetchEventTypes = async () => {
  try {
    const { data, error } = await supabase
      .from('event_types')
      .select('*')
      .order('name_en')

    if (error) throw error
    eventTypes.value = data || []
  } catch (error) {
    console.error('Error fetching event types:', error)
  }
}

onMounted(async () => {
  await Promise.all([
    fetchEvents(),
    fetchIslands(),
    fetchEventTypes(),
  ])

  // Subscribe to real-time updates
  supabase
    .channel('events_changes')
    .on(
      'postgres_changes',
      {
        event: '*',
        schema: 'public',
        table: 'events',
      },
      () => {
        fetchEvents()
      }
    )
    .subscribe()
})
</script>

<style scoped>
.events-page {
  min-height: 100vh;
  background: #f8f9fa;
}

.header-bar {
  background: linear-gradient(135deg, #0033A0 0%, #0046B8 30%, #FFCC00 70%, #FFD700 100%) !important;
  box-shadow: 0 4px 16px rgba(0, 51, 160, 0.3) !important;
}

.header-brand-container {
  display: flex !important;
  flex-direction: row !important;
  align-items: center !important;
  gap: 12px !important;
  width: auto !important;
  height: auto !important;
}

.header-brand-container .palm-icon-header {
  flex-shrink: 0 !important;
  margin: 0 !important;
  padding: 0 !important;
  width: 32px !important;
  height: 32px !important;
  filter: drop-shadow(0 2px 4px rgba(0, 0, 0, 0.2)) !important;
}

.header-title-text {
  margin: 0 !important;
  padding: 0 !important;
  line-height: 1.2 !important;
  white-space: nowrap !important;
  color: white !important;
  font-size: 1.5rem !important;
  font-weight: 700 !important;
}

.locale-dropdown {
  min-width: 160px;
}

.locale-dropdown :deep(.v-field) {
  background-color: rgba(255, 255, 255, 0.25) !important;
  border: 2px solid rgba(255, 255, 255, 0.5) !important;
  border-radius: 10px;
  backdrop-filter: blur(10px);
}

.locale-dropdown :deep(.v-field:hover) {
  background-color: rgba(255, 255, 255, 0.35) !important;
  border-color: rgba(255, 255, 255, 0.7) !important;
}

.locale-dropdown :deep(.v-field--focused) {
  background-color: rgba(255, 255, 255, 0.4) !important;
  border-color: rgba(255, 255, 255, 0.9) !important;
}

.locale-dropdown :deep(.v-field__input) {
  color: white !important;
  font-weight: 600;
}

.locale-dropdown :deep(.v-field__prepend-inner) {
  color: white !important;
  opacity: 0.9;
}

.locale-dropdown :deep(.v-select__selection) {
  color: white !important;
  font-weight: 600;
}

.locale-dropdown :deep(.v-menu__content) {
  background: white;
  border-radius: 10px;
}

.locale-dropdown :deep(.v-select__menu-icon) {
  color: white !important;
  opacity: 0.9;
}

.filters-section {
  background: white;
  padding: 32px 40px;
  margin-top: 24px;
  border-radius: 20px;
  border: 1px solid rgba(0, 0, 0, 0.08);
  box-shadow: 0 4px 20px rgba(0, 0, 0, 0.08);
  margin-left: 16px;
  margin-right: 16px;
  max-width: 1400px;
  margin-left: auto;
  margin-right: auto;
}

.main-content {
  max-width: 1400px;
  padding: 40px 16px;
  margin: 0 auto;
}

.event-count-display {
  display: flex;
  align-items: baseline;
  gap: 8px;
}

.event-count-number {
  font-size: 2rem;
  font-weight: 700;
  background: linear-gradient(135deg, #0033A0 0%, #FFCC00 100%);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
  line-height: 1;
}

.event-count-label {
  font-size: 1rem;
  color: #666;
  font-weight: 500;
}

.view-toggle-modern {
  display: flex !important;
  gap: 6px !important;
  background: white !important;
  padding: 6px !important;
  border-radius: 14px !important;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.1) !important;
  border: 1px solid rgba(0, 0, 0, 0.08) !important;
}

.view-toggle-modern .view-btn,
.view-toggle-modern .view-btn.v-btn,
.view-toggle-modern .view-btn.v-btn--variant-flat,
.view-toggle-modern .view-btn.v-btn--variant-text {
  border-radius: 10px !important;
  text-transform: none !important;
  font-weight: 600 !important;
  letter-spacing: 0.3px !important;
  min-width: 130px !important;
  transition: all 0.2s cubic-bezier(0.4, 0, 0.2, 1) !important;
  border: none !important;
  outline: none !important;
}

.view-btn {
  border-radius: 10px !important;
  text-transform: none !important;
  font-weight: 600 !important;
  letter-spacing: 0.3px !important;
  min-width: 130px !important;
  transition: all 0.2s cubic-bezier(0.4, 0, 0.2, 1) !important;
  border: none !important;
  outline: none !important;
}

.view-btn.v-btn {
  border-radius: 10px !important;
  text-transform: none !important;
  font-weight: 600 !important;
  border: none !important;
  outline: none !important;
}

.view-btn:hover {
  transform: translateY(-1px);
  background-color: rgba(0, 51, 160, 0.15) !important;
  color: #0033A0 !important;
  box-shadow: 0 4px 12px rgba(0, 51, 160, 0.2) !important;
  border: none !important;
  outline: none !important;
}

.view-btn:hover .v-icon {
  color: #0033A0 !important;
}

.view-active:hover {
  background-color: #0033A0 !important;
  color: white !important;
  box-shadow: 0 4px 12px rgba(0, 51, 160, 0.3) !important;
}

.view-active:hover .v-icon {
  color: white !important;
}

.view-active:hover :deep(.v-icon) {
  color: white !important;
}

.view-btn:focus {
  outline: none !important;
  border: none !important;
}

.view-active {
  background-color: #0033A0 !important;
  color: white !important;
  box-shadow: 0 2px 8px rgba(0, 51, 160, 0.3) !important;
  border: none !important;
  outline: none !important;
}

.view-active.v-btn {
  background-color: #0033A0 !important;
  color: white !important;
}

.view-active.v-btn:hover {
  background-color: #0033A0 !important;
  color: white !important;
}

.view-active .v-icon {
  color: white !important;
}

.view-active:hover .v-icon {
  color: white !important;
}

.view-active :deep(.v-icon) {
  color: white !important;
}

.calendar-section {
  background: white;
  border-radius: 20px;
  padding: 32px;
  box-shadow: 0 4px 20px rgba(0, 0, 0, 0.08);
  border: 1px solid rgba(0, 0, 0, 0.06);
}

.events-section {
  margin-top: 0;
}

.events-grid {
  gap: 24px 0;
}

.event-col {
  padding: 0 12px;
}

.empty-state {
  min-height: 500px;
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 80px 20px;
}

.empty-state-content {
  text-align: center;
  max-width: 500px;
}

.empty-state-content h3 {
  color: #1a1a1a;
  font-weight: 600;
}

@media (max-width: 960px) {
  .section-title {
    font-size: 1.5rem;
  }
  
  .section-icon {
    size: 32px;
  }
  
  .filters-section {
    padding: 24px 0;
  }
  
  .view-btn {
    min-width: 120px;
  }
}
</style>
