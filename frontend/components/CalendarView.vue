<template>
  <div class="calendar-view">
    <v-progress-linear
      v-if="loading"
      indeterminate
      color="primary"
      class="mb-4"
    />

    <div v-if="!loading && events.length === 0" class="text-center pa-8">
      <v-icon size="64" color="grey-lighten-1" class="mb-4">mdi-calendar-remove</v-icon>
      <p class="text-h6 text-grey">{{ $t('events.noEvents') }}</p>
    </div>

    <div v-else-if="!loading && events.length > 0" class="calendar-container">
      <FullCalendar
        ref="calendarRef"
        :options="calendarOptions"
        class="full-calendar"
      />
    </div>

    <v-dialog v-model="showEventDialog" max-width="600">
      <v-card v-if="selectedEvent" class="event-dialog">
        <v-img
          v-if="selectedEvent.image_url"
          :src="selectedEvent.image_url"
          height="200"
          cover
        />
        <v-card-title class="text-h5">{{ selectedEvent.title }}</v-card-title>
        <v-card-subtitle class="text-h6">
          {{ formatDate(selectedEvent.date_start) }}
        </v-card-subtitle>
        <v-card-text>
          <p v-if="selectedEvent.description" class="text-body-1 mb-4">{{ selectedEvent.description }}</p>
          <div v-if="selectedEvent.location" class="mb-2">
            <v-icon small class="mr-2">mdi-map-marker</v-icon>
            <strong>{{ $t('events.location') }}:</strong> {{ selectedEvent.location }}
          </div>
          <div v-if="selectedEvent.venue" class="mb-2">
            <v-icon small class="mr-2">mdi-store</v-icon>
            <strong>{{ $t('events.venue') }}:</strong> {{ selectedEvent.venue }}
          </div>
          <div v-if="selectedEvent.parking_info" class="mb-2">
            <v-icon small class="mr-2" color="success">mdi-parking</v-icon>
            <strong>{{ $t('events.parking') }}:</strong> {{ selectedEvent.parking_info }}
          </div>
        </v-card-text>
        <v-card-actions>
          <v-spacer />
          <v-btn
            v-if="selectedEvent.ticket_url"
            :href="selectedEvent.ticket_url"
            target="_blank"
            color="primary"
            size="large"
            prepend-icon="mdi-ticket"
          >
            {{ $t('events.buyTickets') }}
          </v-btn>
          <v-btn
            @click="showEventDialog = false"
            variant="outlined"
          >
            Close
          </v-btn>
        </v-card-actions>
      </v-card>
    </v-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, watch, onMounted, nextTick } from 'vue'
import FullCalendar from '@fullcalendar/vue3'
import dayGridPlugin from '@fullcalendar/daygrid'
import timeGridPlugin from '@fullcalendar/timegrid'
import listPlugin from '@fullcalendar/list'
import interactionPlugin from '@fullcalendar/interaction'
import type { CalendarOptions } from '@fullcalendar/core'
import type { Database } from '~/types/database'

interface Props {
  events: Database['public']['Tables']['events']['Row'][]
  loading: boolean
}

const props = defineProps<Props>()

const showEventDialog = ref(false)
const selectedEvent = ref<Database['public']['Tables']['events']['Row'] | null>(null)
const calendarRef = ref<InstanceType<typeof FullCalendar> | null>(null)

const handleEventClick = (info: any) => {
  if (info.event.extendedProps?.eventData) {
    selectedEvent.value = info.event.extendedProps.eventData
    showEventDialog.value = true
  }
}

const calendarEvents = computed(() => {
  if (!props.events || props.events.length === 0) {
    return []
  }
  
  const processedEvents = props.events.map(event => {
    try {
      const startDate = new Date(event.date_start)
      const endDate = event.date_end ? new Date(event.date_end) : new Date(startDate.getTime() + 2 * 60 * 60 * 1000) // Default 2 hours
      
      // Check if event spans multiple days
      const startDateOnly = new Date(startDate.getFullYear(), startDate.getMonth(), startDate.getDate())
      const endDateOnly = new Date(endDate.getFullYear(), endDate.getMonth(), endDate.getDate())
      const daysDifference = Math.ceil((endDateOnly.getTime() - startDateOnly.getTime()) / (1000 * 60 * 60 * 24))
      
      // If event spans multiple days (more than 1 day), treat it as all-day
      // FullCalendar expects end date to be exclusive, so we add 1 day for display
      const isMultiDay = daysDifference >= 1
      
      if (isMultiDay) {
        // For multi-day events, use date-only format and set allDay to true
        // FullCalendar expects end date to be exclusive (one day after), so add 1 day
        const endDateExclusive = new Date(endDateOnly)
        endDateExclusive.setDate(endDateExclusive.getDate() + 1)
        
        return {
          id: String(event.id),
          title: event.title,
          start: startDateOnly.toISOString().split('T')[0],
          end: endDateExclusive.toISOString().split('T')[0],
          allDay: true,
          backgroundColor: '#1976D2',
          borderColor: '#1565C0',
          textColor: '#ffffff',
          extendedProps: {
            eventData: event,
          },
        }
      } else {
        // Single day events with time
        return {
          id: String(event.id),
          title: event.title,
          start: startDate.toISOString(),
          end: endDate.toISOString(),
          allDay: false,
          backgroundColor: '#1976D2',
          borderColor: '#1565C0',
          textColor: '#ffffff',
          extendedProps: {
            eventData: event,
          },
        }
      }
    } catch (error) {
      console.error('Error processing event:', event, error)
      return null
    }
  }).filter(event => event !== null)
  
  return processedEvents
})

// Set initial date to November 2024 where most events are
const initialDate = computed(() => {
  if (calendarEvents.value.length > 0 && calendarEvents.value[0]?.start) {
    const start = calendarEvents.value[0].start
    // Handle both date strings and ISO strings
    if (typeof start === 'string') {
      return start.split('T')[0]
    }
  }
  return new Date().toISOString().split('T')[0]
})

const calendarOptions = computed<CalendarOptions>(() => {
  const options: CalendarOptions = {
    plugins: [dayGridPlugin, timeGridPlugin, listPlugin, interactionPlugin],
    initialView: 'dayGridMonth',
    initialDate: initialDate.value,
    events: calendarEvents.value,
    headerToolbar: {
      left: 'prev,next today',
      center: 'title',
      right: 'dayGridMonth,timeGridWeek,listWeek',
    },
    buttonText: {
      today: 'Today',
      prev: '◄',
      next: '►',
      month: 'Month',
      week: 'Week',
      list: 'List',
    },
    firstDay: 1, // Monday
    eventClick: handleEventClick,
    eventDisplay: 'block',
    height: 'auto',
    aspectRatio: 1.8,
    displayEventTime: false,
    dayMaxEvents: 4,
    moreLinkClick: 'popover',
    navLinks: false,
    editable: false,
    selectable: false,
    dayMaxEventRows: 4,
    views: {
      dayGridMonth: {
        dayMaxEvents: 4,
        moreLinkClick: 'popover',
      },
      timeGridWeek: {
        slotMinTime: '06:00:00',
        slotMaxTime: '23:00:00',
      },
      timeGridDay: {
        slotMinTime: '06:00:00',
        slotMaxTime: '23:00:00',
      },
      listWeek: {
        listDayFormat: { weekday: 'long', month: 'long', day: 'numeric', year: 'numeric' },
        listDaySideFormat: false,
      },
    },
  }
  
  return options
})

// Watch for changes and update calendar
watch(() => calendarEvents.value, () => {
  if (calendarRef.value?.getApi()) {
    const api = calendarRef.value.getApi()
    api.removeAllEvents()
    api.addEventSource(calendarEvents.value)
  }
}, { deep: true })

// Watch calendar date changes to update today button style
onMounted(() => {
  nextTick(() => {
    updateTodayButtonStyle()
    if (calendarRef.value?.getApi()) {
      const api = calendarRef.value.getApi()
      api.on('datesSet', updateTodayButtonStyle)
    }
  })
})

const updateTodayButtonStyle = () => {
  nextTick(() => {
    if (calendarRef.value?.getApi()) {
      const api = calendarRef.value.getApi()
      const currentView = api.view
      const currentDate = api.getDate()
      const today = new Date()
      
      // Check if we're viewing the current month/week
      let isViewingCurrentPeriod = false
      
      if (currentView.type === 'dayGridMonth') {
        // For month view, check if current month is displayed
        isViewingCurrentPeriod = 
          currentDate.getFullYear() === today.getFullYear() &&
          currentDate.getMonth() === today.getMonth()
      } else if (currentView.type === 'timeGridWeek' || currentView.type === 'listWeek') {
        // For week/list view, check if current week is displayed
        const viewStart = new Date(currentView.activeStart)
        const viewEnd = new Date(currentView.activeEnd)
        isViewingCurrentPeriod = 
          today >= viewStart && today < viewEnd
      }
      
      // Find the today button and update its style/state
      const toolbarElement = document.querySelector('.fc-header-toolbar')
      if (toolbarElement) {
        const buttons = toolbarElement.querySelectorAll('.fc-button')
        buttons.forEach((btn: Element) => {
          const btnEl = btn as HTMLElement
          if (btnEl.textContent?.toLowerCase().includes('today')) {
            // Disable if viewing current period, enable if not
            if (isViewingCurrentPeriod) {
              btnEl.setAttribute('disabled', 'true')
              btnEl.classList.add('fc-button-disabled')
            } else {
              btnEl.removeAttribute('disabled')
              btnEl.classList.remove('fc-button-disabled')
              // Make it blue when not viewing current period
              btnEl.style.backgroundColor = '#0033A0'
              btnEl.style.borderColor = '#0033A0'
              btnEl.style.color = 'white'
              btnEl.style.fontWeight = '600'
            }
          }
        })
      }
    }
  })
}

const formatDate = (dateString: string) => {
  const date = new Date(dateString)
  return date.toLocaleDateString(undefined, {
    year: 'numeric',
    month: 'long',
    day: 'numeric',
    hour: '2-digit',
    minute: '2-digit',
  })
}
</script>

<style scoped>
.calendar-view {
  width: 100%;
}

.calendar-container {
  background: white;
  border-radius: 12px;
  padding: 24px;
  min-height: 600px;
  box-shadow: 0 2px 8px rgba(0,0,0,0.08);
}

.full-calendar {
  width: 100%;
}

/* Google Calendar-like styling */
:deep(.fc) {
  font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, 'Helvetica Neue', Arial, sans-serif;
}

:deep(.fc-header-toolbar) {
  margin-bottom: 2em;
  padding: 20px 24px;
  background: transparent !important;
  border: none !important;
  border-radius: 0 !important;
}

:deep(.fc-toolbar-chunk:nth-child(2)) {
  flex: 1 !important;
  display: flex !important;
  justify-content: center !important;
}

:deep(.fc-toolbar-title) {
  font-size: 1.875rem;
  font-weight: 700;
  color: #0046B8;
  letter-spacing: -0.02em;
  text-align: center !important;
}

:deep(.fc-toolbar-title a) {
  pointer-events: none !important;
  cursor: default !important;
  text-decoration: none !important;
  color: inherit !important;
}

/* Modern minimal calendar button design */
/* Navigation buttons (prev/next) grouped, today separate - left side */
:deep(.fc-header-toolbar .fc-toolbar-chunk:first-child) {
  display: flex !important;
  gap: 12px !important;
  align-items: center !important;
}

:deep(.fc-header-toolbar .fc-toolbar-chunk:first-child .fc-button-group) {
  display: flex !important;
  gap: 0 !important;
}

/* View buttons (month/week/list) grouped - right side */
:deep(.fc-header-toolbar .fc-toolbar-chunk:last-child) {
  display: flex !important;
  gap: 0 !important;
  align-items: center !important;
}

:deep(.fc-header-toolbar .fc-toolbar-chunk:last-child .fc-button-group) {
  display: flex !important;
  gap: 0 !important;
}

/* Base button styling - clean and minimal */
:deep(.fc-button) {
  background-color: transparent !important;
  border: 1.5px solid #e0e0e0 !important;
  outline: none !important;
  color: #424242 !important;
  font-weight: 500 !important;
  padding: 8px 18px !important;
  border-radius: 8px !important;
  text-transform: none !important;
  letter-spacing: 0.2px !important;
  box-shadow: none !important;
  transition: all 0.2s ease !important;
  min-height: 36px !important;
  font-size: 14px !important;
  margin: 0 !important;
}

/* Hover state - subtle highlight */
:deep(.fc-button:hover) {
  background-color: #f5f5f5 !important;
  border-color: #bdbdbd !important;
  color: #212121 !important;
  box-shadow: 0 1px 3px rgba(0, 0, 0, 0.08) !important;
  transform: none !important;
}

/* Active/selected button - clean blue accent */
:deep(.fc-button-active) {
  background-color: #0033A0 !important;
  border-color: #0033A0 !important;
  color: white !important;
  box-shadow: 0 2px 4px rgba(0, 51, 160, 0.2) !important;
  font-weight: 600 !important;
}

:deep(.fc-button-active:hover) {
  background-color: #0046B8 !important;
  border-color: #0046B8 !important;
  color: white !important;
  box-shadow: 0 3px 6px rgba(0, 51, 160, 0.25) !important;
}

/* Grouped buttons - remove border radius on inner edges */
:deep(.fc-header-toolbar .fc-toolbar-chunk:first-child .fc-button-group .fc-button:first-child),
:deep(.fc-header-toolbar .fc-toolbar-chunk:last-child .fc-button-group .fc-button:first-child) {
  border-top-right-radius: 0 !important;
  border-bottom-right-radius: 0 !important;
  margin-right: 0 !important;
}

:deep(.fc-header-toolbar .fc-toolbar-chunk:first-child .fc-button-group .fc-button:last-child),
:deep(.fc-header-toolbar .fc-toolbar-chunk:last-child .fc-button-group .fc-button:last-child) {
  border-top-left-radius: 0 !important;
  border-bottom-left-radius: 0 !important;
  margin-left: -1px !important;
}

:deep(.fc-header-toolbar .fc-toolbar-chunk:first-child .fc-button-group .fc-button:not(:first-child):not(:last-child)),
:deep(.fc-header-toolbar .fc-toolbar-chunk:last-child .fc-button-group .fc-button:not(:first-child):not(:last-child)) {
  border-radius: 0 !important;
  margin-left: -1px !important;
  margin-right: 0 !important;
}

/* Today button - blue when not viewing current month/week, disabled when viewing */
:deep(.fc-header-toolbar .fc-toolbar-chunk:first-child .fc-button:not(.fc-button-group .fc-button)) {
  background-color: #0033A0 !important;
  border-color: #0033A0 !important;
  color: white !important;
  font-weight: 600 !important;
}

:deep(.fc-header-toolbar .fc-toolbar-chunk:first-child .fc-button:not(.fc-button-group .fc-button):hover:not(:disabled)) {
  background-color: #0046B8 !important;
  border-color: #0046B8 !important;
  color: white !important;
}

:deep(.fc-header-toolbar .fc-toolbar-chunk:first-child .fc-button:not(.fc-button-group .fc-button):disabled) {
  background-color: #f5f5f5 !important;
  border-color: #bdbdbd !important;
  color: #9e9e9e !important;
  cursor: not-allowed !important;
  opacity: 0.6 !important;
}

/* Focus state - remove blue border on click */
:deep(.fc-button:focus) {
  outline: none !important;
  border-color: #e0e0e0 !important;
}

:deep(.fc-button-active:focus) {
  outline: none !important;
  border-color: #0033A0 !important;
}

:deep(.fc-button:not(.fc-button-active):focus) {
  border-color: #e0e0e0 !important;
}

/* Remove blue border on prev/next buttons when clicked */
:deep(.fc-header-toolbar .fc-toolbar-chunk:first-child .fc-button-group .fc-button:focus) {
  border-color: #e0e0e0 !important;
  outline: none !important;
}

:deep(.fc-header-toolbar .fc-toolbar-chunk:first-child .fc-button-group .fc-button:active) {
  border-color: #e0e0e0 !important;
  outline: none !important;
}

:deep(.fc-col-header-cell) {
  background: transparent !important;
  border: none !important;
  border-top: none !important;
  border-bottom: none !important;
  padding: 16px 4px;
}

:deep(.fc-col-header-cell-cushion) {
  color: #424242;
  font-weight: 700;
  font-size: 12px;
  text-transform: uppercase;
  letter-spacing: 1px;
  text-align: center !important;
  width: 100% !important;
  display: block !important;
}

:deep(.fc-daygrid-day-frame) {
  border-color: #e8eaed;
}

:deep(.fc-daygrid-day) {
  border-color: #e8eaed;
  background-color: #fff;
}

:deep(.fc-day-today) {
  background-color: rgba(255, 204, 0, 0.2) !important;
}

:deep(.fc-day-today .fc-daygrid-day-number) {
  color: #0033A0;
  font-weight: 700;
  background: linear-gradient(135deg, #FFCC00 0%, #FFD700 100%);
  border-radius: 50%;
  width: 32px;
  height: 32px;
  display: flex;
  align-items: center;
  justify-content: center;
  box-shadow: 0 2px 6px rgba(255, 204, 0, 0.4);
}

:deep(.fc-daygrid-day-number) {
  color: #3c4043;
  font-size: 13px;
  padding: 8px;
  font-weight: 400;
}

:deep(.fc-day-other .fc-daygrid-day-top) {
  opacity: 0.35;
}

:deep(.fc-event) {
  border-radius: 8px;
  padding: 6px 8px;
  margin: 3px 0;
  cursor: pointer;
  border: none;
  font-size: 13px;
  font-weight: 600;
  box-shadow: 0 2px 6px rgba(0,0,0,0.12);
  transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
  backdrop-filter: blur(4px);
}

:deep(.fc-event:hover) {
  box-shadow: 0 4px 12px rgba(0,0,0,0.2);
  transform: translateY(-2px) scale(1.02);
  z-index: 10;
}

:deep(.fc-event-title) {
  font-weight: 500;
  padding: 0;
}

:deep(.fc-event-time) {
  font-weight: 600;
  margin-right: 4px;
}

:deep(.fc-more-link) {
  color: #0033A0;
  font-weight: 600;
  font-size: 12px;
}

:deep(.fc-more-link:hover) {
  color: #0056D2;
  text-decoration: none;
}

:deep(.fc-popover) {
  border: 1px solid #dadce0;
  border-radius: 8px;
  box-shadow: 0 2px 8px rgba(0,0,0,0.15);
}

:deep(.fc-popover-header) {
  background: #f8f9fa;
  padding: 12px;
  border-bottom: 1px solid #e8eaed;
  font-weight: 500;
}

/* List View Styling - Beautiful Material Design */
:deep(.fc-list-view) {
  border: none !important;
  border-radius: 0 !important;
  overflow: visible !important;
  background: transparent !important;
  padding: 0 !important;
}

:deep(.fc-list-table) {
  border: none !important;
  width: 100% !important;
  border-collapse: separate !important;
  background: transparent !important;
}

:deep(.fc-list-table thead),
:deep(.fc-list-table tbody) {
  border: none !important;
  background: transparent !important;
}

:deep(.fc-list-day) {
  background: transparent !important;
  border: none !important;
  padding: 0 !important;
  margin: 0 0 8px 0 !important;
}

:deep(.fc-list-day td) {
  background: transparent !important;
  border: none !important;
  padding: 0 !important;
}

:deep(.fc-list-day-cushion) {
  font-size: 14px !important;
  font-weight: 600 !important;
  color: #70757a !important;
  padding: 0 !important;
  text-transform: uppercase !important;
  letter-spacing: 0.5px !important;
  background: transparent !important;
  margin-top: 15px !important;
  margin-bottom: 5px !important;
}

:deep(.fc-list-event) {
  margin: 0 !important;
  border-radius: 20px !important;
  background: white !important;
  border: 1px solid rgba(0, 0, 0, 0.08) !important;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.08) !important;
  transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1) !important;
  overflow: hidden !important;
  cursor: pointer !important;
  position: relative !important;
  display: flex !important;
  align-items: center !important;
}

:deep(.fc-list-event:hover) {
/*   transform: translateY(-8px) scale(1.01) !important;
  box-shadow: 0 12px 24px rgba(0, 51, 160, 0.15) !important;
  border-color: rgba(0, 51, 160, 0.25) !important; */
}

:deep(.fc-list-event tr) {
  display: flex !important;
  align-items: stretch !important;
  width: 100% !important;
}

:deep(.fc-list-day th) {
  border: none !important;
  margin-top: 10px !important;
}

:deep(.fc-list-event td) {
  border: none !important;
  padding: 0 !important;
  vertical-align: middle !important;
  background: transparent !important;
  display: flex !important;
  align-items: center !important;
}

/* Time cell styling */
:deep(.fc-list-event-time) {
  padding: 24px 28px !important;
  min-width: 140px !important;
  max-width: 140px !important;
  text-align: left !important;
  background: linear-gradient(135deg, rgba(0, 51, 160, 0.05) 0%, rgba(0, 51, 160, 0.02) 100%) !important;
  color: #0033A0 !important;
  font-weight: 700 !important;
  font-size: 15px !important;
  white-space: nowrap !important;
  border-right: 1px solid rgba(0, 0, 0, 0.06) !important;
  letter-spacing: 0.3px !important;
}

/* Title cell styling */
:deep(.fc-list-event-title) {
  padding: 24px 28px !important;
  font-size: 17px !important;
  font-weight: 700 !important;
  color: #1a1a1a !important;
  letter-spacing: -0.01em !important;
  line-height: 1.5 !important;
  flex: 1 !important;
}

:deep(.fc-list-event:hover .fc-list-event-title) {
  color: #0033A0 !important;
}

:deep(.fc-list-event:hover .fc-list-event-time) {
  background: linear-gradient(135deg, rgba(0, 51, 160, 0.08) 0%, rgba(0, 51, 160, 0.04) 100%) !important;
}

:deep(.fc-list-event-dot) {
  display: none !important;
}

:deep(.fc-list-event.fc-event-past) {
  opacity: 0.65 !important;
}

:deep(.fc-list-event.fc-event-past:hover) {
  opacity: 0.95 !important;
}

:deep(.fc-list-empty) {
  padding: 80px 24px !important;
  text-align: center !important;
  color: #70757a !important;
  font-size: 16px !important;
  background: transparent !important;
}

:deep(.fc-list) {
  border: none !important;
}

:deep(.fc-timegrid-slot) {
  height: 48px;
}

:deep(.fc-timegrid-axis) {
  font-size: 12px;
  color: #70757a;
}

:deep(.fc-timegrid-event) {
  border-radius: 4px;
  padding: 4px;
}

:deep(.fc-scrollgrid-section-header) {
  border-color: #e8eaed;
}

:deep(.fc-scrollgrid) {
  border-color: #e8eaed;
}

.event-dialog {
  border-radius: 12px;
}
</style>
